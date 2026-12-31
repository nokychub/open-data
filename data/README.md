<p align="center"><a href="https://nokychub.com/open-data"><img src="../assets/data.png" alt="nokychub data: No ID needed. We only ask for attribution." width="100%"></a></p>

| File | What is in it |
|---|---|
| [scams.json](scams.json) | Services that other sites report as scams, each with its sources and what they say |
| [scam-domains.csv](scam-domains.csv) | The same reports, one line per reported domain |
| [fake-copies.json](fake-copies.json) | Fake copies: websites that pretend to be a service from our directory, with the real one |
| [fake-copies.csv](fake-copies.csv) | The same list as a table |
| [fake-copies-hosts.txt](fake-copies-hosts.txt) | The same list as a block list in hosts format |
| [open-data-scams.json](open-data-scams.json) | Scam records of other sites that share open data, each with its source, not checked by us |
| [cautions.json](cautions.json) | Sites that need attention: indirect signs we noticed ourselves, with what we saw and when |
| [delisted.json](delisted.json) | Services that shut down or were removed, with the reason |
| [services.json](services.json) | Every listed service with its grade |
| [services.csv](services.csv) | The same list as a table |

## Read this first

- **A scam report** is what the linked source says. We did not test the case ourselves unless the entry says so.
- **A fake copy** was confirmed by a person before it went on the list. A site that is not on the list can still be fake.
- **A record in `open-data-scams.json`** belongs to the site named in it. We only pass it on: we did not check it, and some are hacks, not scams. If you use it, name that site.
- **A caution** is not proof of fraud. Do not use `cautions.json` as a block list.
- **An entry can change or go away.** A report stays public only while at least one of its sources is online.
- **No grade** means it is not decided yet, or the entry is software or an information site.

## Live files

This folder is refreshed once a day. For the current state use the API, no key needed:

```
https://nokychub.com/api/v1/scams.json
https://nokychub.com/api/v1/fake-copies.json
https://nokychub.com/api/v1/open-data-scams.json
https://nokychub.com/api/v1/cautions.json
https://nokychub.com/api/v1/delisted.json
https://nokychub.com/api/v1/services.json
https://nokychub.com/api/v1/services.csv
```

To follow changes, use the [RSS feed](https://nokychub.com/feed.xml) or the commit history of this folder.

[Back to the start](../README.md)
