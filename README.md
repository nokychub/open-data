# nokychub: open data and MCP server

[nokychub](https://nokychub.com) is a directory of services you can use with Monero or Zcash and without KYC. Each service is graded A, B or C from its own terms, with sources.

This repository holds two things:

- `data/`: daily copies of our public data files
- `mcp/`: how to connect to our MCP server

The site itself is not in this repository.

## Data

| File | What is in it |
|---|---|
| [data/scams.json](data/scams.json) | Services that other sites report as scams, each with its sources and what they say |
| [data/scam-domains.csv](data/scam-domains.csv) | The same reports, one line per reported domain |
| [data/cautions.json](data/cautions.json) | Sites that need attention: indirect signs we noticed ourselves, with what we saw and when |
| [data/delisted.json](data/delisted.json) | Services that shut down or were removed, with the reason |
| [data/services.json](data/services.json) | Every listed service with its grade |
| [data/services.csv](data/services.csv) | The same list as a table |

How to read it:

- A scam report is what the linked source says. We did not test the case ourselves unless the entry says so.
- A caution is not proof of fraud. Do not use `cautions.json` as a block list.
- An entry can change or go away: a report stays public only while at least one of its sources is online.
- The live files are at `https://nokychub.com/api/v1/`, for example [scams.json](https://nokychub.com/api/v1/scams.json). Use them when you need today's state.

To follow changes, use the [RSS feed](https://nokychub.com/feed.xml) or the commit history of `data/`.

## MCP server

Endpoint: `https://nokychub.com/mcp` (streamable HTTP, no account, no key). Setup and the list of tools: [mcp/README.md](mcp/README.md).

## Corrections

Wrong or outdated entry? Open an issue with a source, or write to info@nokychub.com. If your service is named here and the case is resolved, tell us and we update the entry.

Please do not post personal data, order numbers or addresses in issues. Private reports: https://nokychub.com/report

## Licence

Our own data and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), attribution "nokychub.com". Quotes from the terms of services belong to their owners and are quoted for reference. `tools/update.py` is under the MIT licence, see its header.
