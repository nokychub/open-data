<p align="center"><a href="https://nokychub.com"><img src="../assets/mcp.png" alt="nokychub MCP server: No account. No key. No questions." width="100%"></a></p>

A remote MCP server. Nothing to install.

- Endpoint: `https://nokychub.com/mcp`
- Transport: streamable HTTP (POST), protocol 2025-06-18
- Limit: 120 tool calls a minute for all users together
- Registry name: `com.nokychub/directory`

## Connect

Add the endpoint above to your client as a streamable HTTP server. [server.json](server.json) is our entry in the official MCP registry.

Test without a client:

```
curl -s https://nokychub.com/mcp -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## Read tools

| Tool | What it does |
|---|---|
| `search_services` | Search listed services by text, category, coin or grade |
| `get_service` | One service: grade, what it asks for, sources, addresses |
| `list_categories` | All categories with the number of services |
| `list_delisted` | Services that shut down or were removed, with the reason |
| `list_scam_reports` | Services that other sites report as scams, with sources |

## Tools that send something

| Tool | What it does |
|---|---|
| `list_ad_slots`, `quote_ad`, `get_ad_challenge`, `place_ad_order`, `get_ad_order` | Order an ad for a listed service, paid in Monero |
| `get_submit_challenge`, `submit_service`, `get_submission` | Suggest a service for review |

`place_ad_order` and `submit_service` create a real order or suggestion. Let a client call them only when you want that.

## Reading the answers

- Grade A: never asks. B: only when flagged. C: depends. No grade: not decided yet, or the entry is software or an information site.
- `grade_preliminary: true` means the operator has not confirmed the grade yet.
- A scam report is the word of the linked source. A caution is a set of indirect signs, not proof.

Full description: https://nokychub.com/llms.txt

[Back to the start](../README.md)
