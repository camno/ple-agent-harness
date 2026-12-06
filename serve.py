# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""E3a harness (Nov 22, 2026): E0 with delivery insurance only. Built from the E2 code with
the checklist, checks, source support and completion gate switched off: E0's system prompt,
E0's tools, E0's finish (the model's final reply ends the run). Kept from E1/E2: the parts
listed below except the checklist (batch 2), with E2's task-folder deliverable paths, no
placeholders while the model works, and the $10 runaway guard on billed spend.

Original E1 description, for the kept parts:
E1 harness (batch 1): E0 (minimal + task MCP) plus the model-independent parts of the
E1 reliability bundle (E1 pre-registration v1.4 sections 2 and 6, E1_CLARIFICATIONS C4, C5,
C7):

  - deliverable guarantee: required paths from the instruction, placeholder skeletons,
    checks by code (exists, parses, not a placeholder);
  - copy-on-change checkpoints after every tool call and code-only selection at the end;
  - one wall-clock cutoff: nothing dispatched after T1 = D - 10 min, every timeout ends by
    T1, validation until T2 = D - 3 min;
  - runtime cost control (E2): a runaway guard at $10.00 of spend so far (billed usage plus
    realistic charges for unreported calls; refused calls $0), SDK retries off, every retry
    a new admitted dispatch, per-call audit of estimate and billed cost;
  - a finalizer on every exit path that selects and restores the package by code and sends
    the PLE_RECORD line last.
Batch 2: the requirements checklist with versioning, executable checks run against each
package, the narrow source-support check, and the feasibility-first completion gate
(refusals, stall stop), all through six tools (e1/tools.py).
"""

import asyncio
import json
import os
import re

import openai
import taskbridge

from e1 import checkpoints, deliver, finalize, gate, record
from e1 import tools as e1tools
from e1 import clock as e1clock
from e1 import cost as e1cost

MODEL = os.environ["MODEL_NAME"]
# The model's highest reasoning level: max for Claude, GLM, GPT-6 and
# DeepSeek-V4, high for the others (Gemini refuses max). REASONING_EFFORT
# overrides it.
MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
EFFORT = os.environ.get("REASONING_EFFORT") or (
    "max" if any(m in MODEL.lower() for m in MAX_EFFORT_MODELS) else "high"
)
RESULT_CHARS = 20_000  # a longer tool result loses its middle
# Seconds between retries once the SDK's own quick retries are exhausted.
RETRY_WAITS = (5, 15, 30, 60, 120)
# How endpoints word a 400 saying the conversation no longer fits the context
# window: Claude, OpenAI and vLLM, Gemini, xAI.
CONTEXT_FULL = re.compile(
    r"context.?(length|window)|prompt is too long|maximum prompt length"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
CUT_KEEP = 1000  # characters a tool result keeps once the context is full
# times in a row an empty or cut-off reply gets a "continue" before the run
# stops
MAX_NUDGES = 3
# lower it for a small context window
MAX_OUTPUT_TOKENS = int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))
# Claude caches a prompt prefix only when marked with cache_control. Each call
# marks the system prompt and the latest message (using 2 of Claude's 4 cache
# breakpoints) so each turn reads the prior conversation from cache. Other
# providers cache automatically without markers.
CACHE_MARK = "claude" in MODEL.lower()

# The evaluator sets OPENAI_BASE_URL and OPENAI_API_KEY for every model.
# The SDK handles quick retries; recover() handles longer backoffs. Because
# calls are non-streaming, a max-effort response can take over 15 minutes
# before any bytes arrive, so the timeout matches the egress proxy's 30-minute
# idle limit.
# E1: no SDK retries; every retry is a new dispatch through the cost admission check.
client = openai.AsyncOpenAI(max_retries=0, timeout=1800)

# E3a: E0's system prompt, word for word; no checklist workflow (E1 to E3 pulled the model
# toward satisfying its own constraints rather than optimizing the design)
SYSTEM = """You are an expert engineer working on a task in a Linux container with no internet access. Your tools \
act inside it, and bash starts in {workdir}. Read the task and the files it points to before you start. Compute with \
code, not by hand. Write each deliverable exactly where and in the format the task asks, then open it again to check \
it. When you are done, reply without calling a tool: a short summary of each deliverable, where it is, and the key \
results.{mcp}"""


def tool(name, description, **params):
  """Builds an OpenAI function-tool definition dictionary.

  Args:
    name: Tool function name.
    description: Human-readable tool description.
    **params: Parameter names mapped to their JSON Schema type strings.

  Returns:
    An OpenAI function-tool specification dictionary.
  """
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": {k: {"type": v} for k, v in params.items()},
              "required": list(params),
          },
      },
  }


TOOLS = [
    tool(
        "bash",
        "Run a bash command (600 s limit) and return its exit code and output.",
        command="string",
    ),
    tool("read_file", "Read a text file.", path="string"),
    tool(
        "write_file",
        "Create or overwrite a file; parent folders are created.",
        path="string",
        content="string",
    ),
]

# Task MCP servers (project apps: documents, spreadsheets, email, CAD). A small
# catalog is offered as direct function tools; a larger one is listed by name in
# the system prompt and reached through mcp_find and mcp_call, as in Google's
# custom-openai sample.
DIRECT_MCP_CHARS = 40_000  # schema JSON offered directly, at most
MAX_TOOLS = 128  # function tools offered in all, at most
MCP_TOOLS = [
    tool(
        "mcp_find",
        "Show the description and parameters of the task's own tools that"
        " match a query (a tool name, or words describing what you need).",
        query="string",
    ),
    tool(
        "mcp_call",
        "Run one of the task's own tools by its listed name.",
        tool="string",
        arguments="object",
    ),
]
MCP_DIRECT = """

The task also offers its own tools (the functions named <server>__<tool>). Use them to read and change the project \
apps they serve."""
MCP_CATALOG = """

The task also offers its own tools, listed below by server. Call mcp_find to see a tool's parameters, then mcp_call \
to run it.
{catalog}"""


def clip(text):
  """Truncates `text` in the middle if it exceeds `RESULT_CHARS` characters.

  Args:
    text: Tool output string to clip.

  Returns:
    The original string if within `RESULT_CHARS`, or a middle-truncated string.
  """
  if len(text) <= RESULT_CHARS:
    return text
  half = RESULT_CHARS // 2
  return (
      f"{text[:half]}\n[... {len(text) - RESULT_CHARS} characters cut"
      f" ...]\n{text[-half:]}"
  )


def marked(messages):
  """Returns the messages a model call sends.

  For Claude, this is a copy whose system prompt and newest message carry
  `cache_control`. The stored conversation stays as it is, so each turn marks
  its own newest message.

  Args:
    messages: The conversation so far, in OpenAI chat format.

  Returns:
    `messages` itself for other models, or the marked copy for Claude.
  """
  if not CACHE_MARK:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


def unique_name(name, taken):
  """Truncates `name` to 64 characters and appends `_2`, `_3`, ... if taken.

  Args:
    name: Desired function name.
    taken: Mapping of names already in use.

  Returns:
    A unique function name of at most 64 characters.
  """
  candidate, n = name[:64], 1
  while candidate in taken:
    n += 1
    candidate = f"{name[:63 - len(str(n))]}_{n}"
  return candidate


# Schema keywords sent as direct function parameters only when absent: Gemini
# accepts a subset of JSON Schema for function declarations, and a rejected
# declaration fails the whole model request. Tools whose schemas use them are
# reached through mcp_find and mcp_call instead.
UNSAFE_SCHEMA_KEYS = frozenset({
    "$ref", "$defs", "definitions", "allOf", "oneOf", "not", "if", "then",
    "else", "patternProperties", "dependentSchemas", "dependentRequired",
    "unevaluatedProperties", "propertyNames", "$id", "$anchor",
    "dependencies",
})
MAX_SCHEMA_DEPTH = 32  # deeper schemas go through mcp_find and mcp_call


def function_name(server, name, taken):
  """Builds a unique function name that Gemini accepts.

  Characters other than letters, digits, `_` and `-` become `_`, and a name
  that does not start with a letter or underscore gets a `t_` prefix.

  Args:
    server: MCP server name.
    name: Tool name on that server.
    taken: Mapping of names already in use.

  Returns:
    A unique function name of at most 64 characters.
  """
  base = re.sub(r"[^A-Za-z0-9_-]", "_", f"{server}__{name}")
  if not re.match(r"[A-Za-z_]", base):
    base = f"t_{base}"
  return unique_name(base, taken)


def simple_schema(schema):
  """Returns whether `schema` avoids the keywords in `UNSAFE_SCHEMA_KEYS`.

  Walks only the places that hold subschemas (`properties` values, `items`,
  `anyOf`, ...), so a property merely named like a keyword is fine and values
  such as `enum` or `default` are not inspected. `additionalProperties` passes
  only as a boolean. The walk is iterative, and a schema nested deeper than
  `MAX_SCHEMA_DEPTH` counts as unsafe.

  Args:
    schema: A JSON Schema (normally a dictionary).

  Returns:
    `True` when the schema is safe to send as function parameters.
  """
  stack = [(schema, 0)]
  while stack:
    node, depth = stack.pop()
    if not isinstance(node, dict):
      if isinstance(node, bool):
        continue
      return False
    if depth > MAX_SCHEMA_DEPTH or UNSAFE_SCHEMA_KEYS & node.keys():
      return False
    extra = node.get("additionalProperties")
    if extra is not None and not isinstance(extra, bool):
      return False
    subschemas = []
    properties = node.get("properties")
    if properties is not None:
      if not isinstance(properties, dict):
        return False
      subschemas += properties.values()
    for key in ("items", "additionalItems", "contains"):
      if key in node:
        value = node[key]
        subschemas += value if isinstance(value, list) else [value]
    for key in ("anyOf", "prefixItems"):
      if key in node:
        if not isinstance(node[key], list):
          return False
        subschemas += node[key]
    stack += [(sub, depth + 1) for sub in subschemas]
  return True


def mcp_text(result):
  """Formats an MCP `tools/call` result as text for the model.

  Args:
    result: The `tools/call` result dictionary.

  Returns:
    The text content, prefixed with `error: ` when the server flags an error.
  """
  parts = []
  content = result.get("content")
  for item in content if isinstance(content, list) else []:
    kind = item.get("type") if isinstance(item, dict) else None
    if kind == "text":
      parts.append(str(item.get("text", "")))
    elif kind in ("resource", "resource_link"):
      parts.append(json.dumps(item)[:RESULT_CHARS])
    else:
      parts.append(f"[{kind or 'unknown'} content not shown]")
  if not parts and result.get("structuredContent") is not None:
    parts.append(json.dumps(result["structuredContent"]))
  text = "\n".join(parts) or "(no content)"
  return f"error: {text}" if result.get("isError") else text


async def connect_mcp(session):
  """Connects to the task's MCP servers and registers their tools.

  A server whose description is malformed or that fails to start is logged
  and skipped, so the run continues with the container tools.

  Args:
    session: Active `taskbridge.Session` for the task.

  Returns:
    A mapping from offered function name to `(client, tool definition)`.
  """
  registry = {}
  for spec in session.mcp_servers or []:
    server = spec.get("name") if isinstance(spec, dict) else None
    try:
      url = spec["url"]
      client = taskbridge.MCPClient(session, url, client="minimal-e0")
      await client.initialize()
      found = await client.list_tools()
    except (
        taskbridge.TaskError, RuntimeError, ValueError, KeyError, TypeError
    ) as exc:
      await record.log(session, f"MCP server {server} unavailable: {exc!r}")
      continue
    for t in found:
      registry[function_name(server or "mcp", t["name"], registry)] = (
          client,
          t,
      )
    await record.log(session, f"MCP server {server}: {len(found)} tools")
  return registry


def mcp_offer(registry, direct=True):
  """Builds the function tools and prompt section that offer `registry`.

  The tools are offered directly when `direct` is set, every schema is simple
  (`simple_schema`), and the catalog fits `DIRECT_MCP_CHARS` and `MAX_TOOLS`.
  Otherwise the prompt lists the tool names and the model reaches them through
  mcp_find and mcp_call.

  Args:
    registry: Mapping from offered name to `(client, tool definition)`.
    direct: Whether direct function tools may be offered at all.

  Returns:
    A tuple `(tools, prompt, is_direct)`.
  """
  if not registry:
    return [], "", False
  functions = [
      {
          "type": "function",
          "function": {
              "name": name,
              "description": (t.get("description") or t["name"])[:1024],
              "parameters": {
                  k: v
                  for k, v in (t.get("inputSchema") or {}).items()
                  if k != "$schema"
              }
              or {"type": "object", "properties": {}},
          },
      }
      for name, (_, t) in registry.items()
  ]
  try:
    fits = (
        direct
        and all(simple_schema(f["function"]["parameters"]) for f in functions)
        and len(json.dumps(functions)) <= DIRECT_MCP_CHARS
        and len(TOOLS) + len(functions) <= MAX_TOOLS
    )
  except (RecursionError, TypeError, ValueError):  # an unserializable schema
    fits = False
  if fits:
    return functions, MCP_DIRECT, True
  servers = {}
  for name in registry:
    servers.setdefault(name.split("__", 1)[0], []).append(name)
  catalog = "\n".join(f"{s}: {', '.join(n)}" for s, n in servers.items())
  return list(MCP_TOOLS), MCP_CATALOG.format(catalog=catalog), False


def find_mcp(registry, query):
  """Lists the MCP tools that best match `query`, with their parameters.

  Args:
    registry: Mapping from offered name to `(client, tool definition)`.
    query: A tool name or words describing what is needed.

  Returns:
    Descriptions and parameter schemas of up to eight matching tools.
  """
  words = [w for w in re.split(r"[^a-z0-9]+", query.lower()) if w]

  def score(item):
    name, (_, t) = item
    text = f"{name} {t.get('description') or ''}".lower()
    return (
        (query == name) * 100
        + sum(w in name.lower() for w in words) * 3
        + sum(w in text for w in words)
    )

  best = [
      item
      for item in sorted(registry.items(), key=score, reverse=True)[:8]
      if score(item) > 0
  ]
  if not best:
    return f"no tool matches {query!r}; the names are listed in the system prompt"
  return clip(
      "\n\n".join(
          f"{name}: {(t.get('description') or '')[:400]}\nparameters:"
          f" {json.dumps(t.get('inputSchema') or {})}"
          for name, (_, t) in best
      )
  )


class Stop(Exception):
  """Ends the work loop; the finalizer then runs. `reason` goes into the record."""

  def __init__(self, reason):
    super().__init__(reason)
    self.reason = reason


async def run_tool(session, fn, mcp, clk):
  """Executes one tool call in the task container (E0 behaviour) under the E1 cutoff:
  nothing is dispatched after T1 and every timeout ends by T1."""
  name = fn["name"]
  try:
    args = json.loads(fn["arguments"] or "{}")
    if not isinstance(args, dict):
      raise TypeError("not a JSON object")
    fn["arguments"] = json.dumps(args, allow_nan=False)
  except (TypeError, ValueError) as exc:
    fn["arguments"] = "{}"
    return (
        f"error: the arguments are not a JSON object ({exc}); send the call"
        " again"
    )
  mcp = mcp or {}
  timeout = clk.timeout(clk.exec_cap)
  if timeout is None:
    raise Stop("deadline")
  try:
    if name == "mcp_find":
      return find_mcp(mcp, str(args.get("query", "")))
    if name == "mcp_call":
      name, args = str(args.get("tool", "")), args.get("arguments")
      if args is None:
        args = {}
      if isinstance(args, str):
        args = json.loads(args) if args.strip() else {}
      if not isinstance(args, dict):
        return (
            "error: mcp_call needs `arguments` as a JSON object of the tool's"
            " parameters"
        )
      json.dumps(args, allow_nan=False)  # ValueError on NaN or Infinity
      if name not in mcp:
        return f"error: no tool named {name!r}; use mcp_find"
    if name in mcp:
      client_, t = mcp[name]
      had_session = "Mcp-Session-Id" in client_.headers
      try:
        result = await asyncio.wait_for(client_.call_tool(t["name"], args), timeout)
      except taskbridge.MCPError as exc:
        if not (had_session and str(exc).startswith("tools/call: HTTP 404:")):
          raise
        client_.headers.pop("Mcp-Session-Id", None)
        retry = clk.timeout(clk.exec_cap)
        if retry is None:
          raise Stop("deadline")
        await asyncio.wait_for(client_.initialize(), retry)
        again = clk.timeout(clk.exec_cap)  # the call gets its own timeout, ending by T1
        if again is None:
          raise Stop("deadline")
        result = await asyncio.wait_for(client_.call_tool(t["name"], args), again)
      return clip(mcp_text(result))
    if name == "bash":
      result = await session.exec(args["command"], timeout_sec=timeout)
      return clip(f"exit code {result['exit_code']}\n{result['output']}")
    if name == "read_file":
      return clip(
          (await asyncio.wait_for(session.read_file(args["path"]), timeout)).decode("utf-8", "replace")
      )
    if name == "write_file":  # atomic: a temporary file in the same folder, then mv
      dl = checkpoints.Deadline(timeout)
      await checkpoints.atomic_write(session, args["path"], args["content"], dl)
      return f"wrote {len(str(args['content']).encode('utf-8'))} bytes to {args['path']}"
    return f"error: there is no tool named {name}"
  except asyncio.TimeoutError:
    return f"error: {name} did not finish within {timeout} s"
  except (taskbridge.TaskError, KeyError, ValueError, RuntimeError) as exc:
    return f"error: {type(exc).__name__}: {exc}"


async def recover(session, messages, exc, waits, clk):
  """E0's recovery, with waits capped at T1. Returns whether to dispatch again; the
  new dispatch goes through the cost admission check like any other."""
  status = getattr(exc, "status_code", None)  # None: no HTTP answer
  if status == 400 and CONTEXT_FULL.search(str(exc)):
    return await shorten(session, messages)
  wait = next(waits, None)
  if wait is None or not (
      status is None or status in (408, 409, 429) or status >= 500
  ):
    return False
  left = clk.until_t1()
  if left is not None:
    if left <= wait + 1:
      return False
    wait = min(wait, left - 1)
  await record.log(session, f"model call failed ({str(exc)[:200]}); again in {wait:.0f} s")
  await asyncio.sleep(wait)
  return True


async def shorten(session, messages):
  """Truncates the older half of long tool results to `CUT_KEEP` characters (E0)."""
  long = [
      n
      for n, m in enumerate(messages)
      if m["role"] == "tool" and len(m["content"]) > 2 * CUT_KEEP
  ]
  if not long:
    return False
  cut = long[: max(1, len(long) // 2)]
  for n in cut:
    messages[n]["content"] = (
        messages[n]["content"][:CUT_KEEP]
        + "\n[... cut to save context; run the tool again if needed]"
    )
  await record.log(session, f"context full: cut {len(cut)} old tool results")
  return True


async def checkpoint(session, state, reason):
  """Copy-on-change after a tool call; never fails the run."""
  t = state.clock.timeout(60)
  if t is None:
    return
  try:
    ck = await state.ckpts.observe(session, t, reason=reason)
    if ck is not None:  # validated when created, under the current checklist version
      await gate.validate(session, state, ck)
  except Exception as exc:  # pylint: disable=broad-exception-caught
    state.note("checkpoint_error", error=f"{type(exc).__name__}: {exc}"[:300])


async def setup(session, state):
  """Deliverable paths and the first checkpoint (E2).

  Paths come from the instruction, relative ones resolved against the task folder it names.
  A path that already exists at the start is an input, not a deliverable, unless it lies in
  an output folder (output/, outputs/, deliverables/, submission/, results/); the task folder
  itself is never one. Bare file names count only if nothing exists there at the start.
  Nothing is written: placeholders appear only in the finalizer, for what is still missing
  at the end (E1 wrote them at the start, and the model spent rounds on them)."""
  state.base = deliver.task_base(session.instruction, session.workdir)
  named = deliver.extract(session.instruction, session.workdir)
  bare = deliver.extract(session.instruction, session.workdir, bare=True)
  t = state.clock.timeout(60)
  if t is None:
    raise Stop("deadline")
  dl = checkpoints.Deadline(t)
  inputs = [p for p in named if p.rstrip("/") == state.base]  # the task folder is never a deliverable
  named = [p for p in named if p not in inputs]
  exists = await checkpoints.exists_paths(session, named + bare, dl)  # no hashing at setup
  paths = []
  for p in named:
    if exists.get(p) and not deliver.in_output_dir(p, state.base):
      inputs.append(p)
    else:
      paths.append(p)
  paths += [p for p in bare if not exists.get(p) and p not in paths]
  state.ckpts.add_paths(paths)
  state.note("deliverables", base=state.base, paths=paths, inputs_skipped=inputs,
             bare_inputs_skipped=[p for p in bare if p not in paths])
  await checkpoint(session, state, "start")


async def work(session, state):
  """E0's loop under the E1 rules (cost admission, cutoff, checkpoints)."""
  clk, meter = state.clock, state.meter
  t = clk.timeout(120)
  if t is None:
    raise Stop("deadline")
  try:  # MCP discovery is bounded like every other call (ends by T1, at most 120 s)
    mcp = await asyncio.wait_for(connect_mcp(session), t)
  except asyncio.TimeoutError:
    await record.log(session, f"MCP discovery did not finish within {t} s; continuing without MCP tools")
    mcp = {}
  mcp_tools, mcp_prompt, mcp_direct = mcp_offer(mcp)
  tools = TOOLS + mcp_tools  # E3a: E0's tools only
  direct_used = False
  messages = [
      {
          "role": "system",
          "content": SYSTEM.format(workdir=session.workdir, mcp=mcp_prompt),
      },
      {"role": "user", "content": session.instruction},
  ]
  nudges, head, waits = 0, "", iter(RETRY_WAITS)
  while True:
    timeout = clk.timeout(1800)
    if timeout is None:
      raise Stop("deadline")
    request = {"model": MODEL, "messages": marked(messages), "tools": tools, "tool_choice": "auto",
               "reasoning_effort": EFFORT, "max_completion_tokens": MAX_OUTPUT_TOKENS}
    ticket = meter.admit(request, MAX_OUTPUT_TOKENS)
    if ticket is None:
      raise Stop("cost")
    state.rounds += 1
    try:
      try:
        reply = await asyncio.wait_for(client.chat.completions.create(**request), timeout)
      except BaseException as exc:
        # every dispatched call is settled, whatever ends it; a call the API refused with
        # an HTTP error status processed nothing and costs $0
        meter.settle(ticket, None, failed=isinstance(exc, openai.APIStatusError))
        raise
    except asyncio.TimeoutError:
      await record.log(session, f"model call {ticket['n']} timed out after {timeout} s; a realistic charge is imputed")
      continue
    except openai.APIError as exc:
      if (
          mcp_direct
          and not direct_used
          and getattr(exc, "status_code", None) == 400
          and not CONTEXT_FULL.search(str(exc))
      ):
        await record.log(session, f"model call rejected with direct MCP tools ({str(exc)[:200]}); switching to mcp_find/mcp_call")
        mcp_tools, mcp_prompt, mcp_direct = mcp_offer(mcp, direct=False)
        tools = TOOLS + mcp_tools  # E3a: E0's tools only
        messages[0]["content"] = SYSTEM.format(workdir=session.workdir, mcp=mcp_prompt)
        continue
      if await recover(session, messages, exc, waits, clk):
        continue
      raise Stop("model error")
    waits = iter(RETRY_WAITS)
    try:
      if reply.usage:
        details = getattr(reply.usage, "prompt_tokens_details", None)
        cached = getattr(details, "cached_tokens", 0) or 0
        meter.settle(ticket, (reply.usage.prompt_tokens, cached, reply.usage.completion_tokens))
      else:
        meter.settle(ticket, None)
    except Exception:  # pylint: disable=broad-exception-caught
      if not meter.settled(ticket):
        meter.settle(ticket, None)  # malformed usage: the estimate is imputed
    if reply.usage and meter.audit and meter.audit[-1].get("billed") is not None:
      await session.usage(MODEL, reply.usage.prompt_tokens, reply.usage.completion_tokens, cached)
    message, cut = (
        reply.choices[0].message,
        reply.choices[0].finish_reason == "length",
    )
    text = head + (message.content or "")
    if text:
      state.final_message = session.final_message = text
    turn = message.model_dump(exclude_none=True)
    if not message.tool_calls:
      if (message.content and not cut) or nudges == MAX_NUDGES:
        raise Stop("done")  # E3a: no completion gate (E0's finish)
      nudges, head = nudges + 1, text
      if message.content:
        messages.append(turn)
      messages.append({
          "role": "user",
          "content": (
              "Your reply was cut off; continue where it stopped."
              if cut
              else "Continue the task, and finish with your summary."
          ),
      })
      continue
    nudges, head = 0, ""
    messages.append(turn)
    for call in turn["tool_calls"]:
      direct_used |= mcp_direct and call["function"]["name"] in mcp
      await record.log(session, f"{call['function']['name']} {call['function']['arguments'][:200]}")
      state.ckpts.synced = False  # a tool may change the deliverables before the next reading
      content = await run_tool(session, call["function"], mcp, clk)  # E3a: E0's tools only
      messages.append({"role": "tool", "tool_call_id": call["id"], "content": content})
      await checkpoint(session, state, f"after {call['function']['name']}")
    left = clk.until_t1()
    if left is not None:
      messages[-1]["content"] += f"\n[{int(left // 60)} minutes left]"


async def solve(session):
  clk = e1clock.Clock.for_session(session)
  state = finalize.RunState(clk, e1cost.CostMeter(), checkpoints.Checkpoints([]))
  reason = "crash"
  try:
    await setup(session, state)
    await work(session, state)
  except Stop as s:
    reason = s.reason
  except (asyncio.CancelledError, taskbridge.Cancelled):
    # the evaluator stopped the run early: container requests are refused from now on;
    # the finalizer sends the record in the short grace period and returns the answer
    reason, state.cancelled = "cancelled", True
  except Exception as exc:  # pylint: disable=broad-exception-caught
    state.note("crash", error=f"{type(exc).__name__}: {exc}"[:500])  # no await before the finalizer
    state.crash_text = f"harness error: {type(exc).__name__}: {exc}"[:2000]
  return await finalize.finalize(session, state, reason)


if __name__ == "__main__":
  taskbridge.run(solve)
