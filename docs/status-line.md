# Status line

The first line a user reads about a run, defined once. It answers "are we done?" and "do you need me?" before any detail. `/spkstack:implement-todo` starts every message of a run with it, `/spkstack:implement-idea` included since it runs those steps, and `/spkstack:spkmode` starts its answer with it when the user asks how the work is going. Change this file first when the format changes, then update those skills.

```
<Done|Not done>: <pushed> of <queue> on <base>. <what is running>. <a flaky test's ticket, if one was filed>. <what the user has to do>.
```

For example:

```
Not done: 5 of 12 on main. W89 building, W93 in review. Nothing needed from you.
Not done: 6 of 12 on main. W90 in review. Filed W131: flaky test `editChat saves`. Nothing needed from you.
Not done: 7 of 12 on main. W94 building. Needs you: W90's rare findings (push or fix), W91 is on hold.
Not done: 7 of 12 on main. W94 building. Needs you: W92 still fails after 3 fix rounds (push, cut, go on, or drop).
Not done: 7 of 12 on main. W94 building. Needs you: which tickets to drop or keep, no new build starts until then.
Not done: 11 of 12 on main. Nothing running. Needs you: W92 is stuck on a conflict.
Not done: 12 of 12 on main. Final check running. Nothing needed from you.
Done: 12 of 12 on main. Nothing running. Nothing needed from you.
Done: 12 of 12 on main. Nothing running. Filed W131: flaky test `editChat saves`. Nothing needed from you.
```

- **Done** only when every ticket in the queue is on `<base>`, `<base>` is not red, the final check is green (when the run needs one), and nothing is running or needed from the user. Anything else is `Not done`. A CI run still going on a pushed commit does not change it, but is named: `CI still going on abc1234`.
- **The queue** is every ticket the user asked for that was not already `done` or `dropped`, blocked ones included, plus the ones added during the run, minus the ones the user dropped. With none, the count reads `nothing left to build`.
- **What is running**: each ticket being worked on, with `building`, `in review`, `fix round <n>`, or `pushing`, `<base> is red, fixing`, and `Final check running`. Otherwise `Nothing running`.
- **A flaky test's ticket** filed in this run: `Filed W<id>: flaky test <name>`, in every message from then on, the report's `Done` line included. It is not in the queue, so the count does not change, and it never makes a run `Not done`.
- **What the user has to do**: everything a ticket or `<base>` waits on them for, each named in a few words. The queue approval, an open question (a ticket's, the rare findings one, the round limit one, one about new scope or a blocker, which tickets to drop or keep after they questioned the goal), a `hold`, a stuck ticket, a denied permission that stops a ticket, a step or a check only they can do. It stays in the line until it is settled. `Nothing needed from you` only when there is none. Something no ticket waits on is not one, and never makes a run `Not done`: updating the main checkout or installing in it, why that checkout was not updated, a leftover file to delete, an offer (the question about the run's lessons is one). It goes in the details.

Every text the user can see counts as a message, a one-sentence note before a tool call included. If a note is not worth the line, do not write it.

The line is true at the moment the message is sent: a build started just before counts as running.

## After it

Details follow on their own lines and stay short: one line per event. Say how a fix or a review went in a few words, and explain more only when the user asks or has to decide something.
