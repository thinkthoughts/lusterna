# RLT-CERT — who did what

| Role | Performed by | What it adds | What it leaves open |
|---|---|---|---|
| Developer | Claude (Anthropic), working for the project owner | registration, code, sealed run, reports | wrote both the tests and the code under test |
| VPS operator | the project owner, on a separate machine | a run on another host, from the published commit | same code, same cases, same owner |
| Archive reviewer | ChatGPT (OpenAI), instructed by the project owner | hash check of every manifested file and inspection of the archives | read the evidence, and did not write a second implementation |

The three roles are distinct, and they are **not independent organizations**. One owner directs all three. The VPS run shows that the result reproduces on another machine, and the archive review shows that the bytes are the sealed ones. Neither is an external audit. "Independent" in this project means a separate run or a separate reviewer, as described here.

The replays call no model. They still rely on Git, GitHub, Python, the Lean toolchain and the external checkers.

The decision calls G01 to G03 "reviewer-identified" and does not name the reviewer.

The identity of the archive reviewer is taken from the owner's decision, which says that the archives were uploaded to ChatGPT and independently inspected.
