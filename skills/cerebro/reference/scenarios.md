# Requests and their mode

Match what the person will do with the answer. When two fit, draw the first and offer the second.

## Close calls

| They say | Mode | Not this one, because |
|---|---|---|
| What does pull request 41 touch? | `change` | `impact` is for a change nobody has made |
| What if I rename this column or drop this service? | `impact` | there is no branch to compare |
| What could fail, and would we know? | `operations`, the failure map | `incident` needs something that happened |
| What happened on Friday when orders stopped? | `incident` | `operations` shows today, not that hour |
| I start on this project on Monday | `start` | `architecture` shows the parts, not where to begin |
| Show me the big picture | `architecture` | `start` is a path to follow |
| What does this app do? I just bought it | `product`, then `start` | `architecture` shows how, not what |
| Who approves a refund, and who is next? | `business` | `lifecycle` follows one request through the code |
| What happens when I tap Refund? | `lifecycle` | `business` follows people |
| Which states can an order be in? | `lifecycle`, states of one thing | `data` shows tables |
| Is this well built? | `audit` | `security` and `performance` each judge one side |
| Is it safe to let customers in? | `security` | `audit` keeps security general |
| May we delete this folder? | `impact` | `structure` shows all folders |
| How should we split this folder? | `structure`, today and target | `design` is for behaviour, not folders |
| Do we have enough tests? | `tests` | `audit` may say that tests are missing, but not which promises are open |
| Should we rewrite it, buy one or keep it? | `design` | `audit` finds weak points but doesn't choose. No audit yet? Look for the weak points first |
| Should we move to another host or database? | `design` | `operations` shows today only |
| Why does this report show the wrong total? | `data`, where a number comes from | one wrong line is a bug: just find it |
| Why is the bill so high? | `performance`, what it costs | |
| I have an idea for an app | `blueprint` | `design` answers one question about how to build |
| Put these findings in Linear | `tickets` | `audit` finds them, and stops at a list |
| Which of our tickets are really done? | `tickets`, sync | a refresh compares drawings with the code, not tickets |
| What should I do now? What matters most this week? | `next`, all projects | `tickets` cuts the work of one project |
| What is left to do in this project? | `tickets` | `next` picks three things and stops |
| Write the task list for the plan | `blueprint`, its task list | `tickets` is for a team that works from a tool |

## By who asks

| Who, and what they need | Mode | Bring out |
|---|---|---|
| Owner without a technical background | `product`, `business` | what works, what is half done, no file names on the cards |
| Someone buying or taking over the company's software | `product`, `audit`, `start` with the accounts table | what nobody has access to |
| New developer, first week | `architecture`, then `start` | the order to read |
| Freelancer handing over to a client | `start`, `operations` | accounts, costs, what runs out |
| Team lead before a big change | `impact`, `design` | the safe order |
| Reviewer of a large pull request | `change` | what moved, what it reaches |
| Auditor or a customer's security form | `security`, `data` | checks that exist, with proof and day |
| Privacy question, "delete my data" | `data`, every copy | copies nobody deletes |
| Support, "customers say it hangs" | `lifecycle`, what breaks | what the user sees, what is saved |
| On call, 3 at night, still broken | none | help first. `incident` afterwards |
| Teacher or student | `lifecycle`, one journey | one idea per diagram |
| Investor or board | `product`, `architecture` | few cards, plain words |

## By kind of project

| Project | Usually worth drawing | Look for |
|---|---|---|
| Web shop | `lifecycle` of the order, `security`, `performance` | paid twice, stock, who sees an order |
| Mobile app | `lifecycle` offline, `operations`, `data` on the device | old versions, no rollback |
| Internal tool, ERP | `business`, `data`, `security` | who may see what, approvals |
| Software many companies share | `security`, `data` | one customer seeing another's data |
| Library or package | `structure`, `impact`, `tests` | what users call, so what you can't change |
| Command line tool, script | `lifecycle` without a click | half finished runs, files overwritten |
| Data pipeline, reports | `data`, `operations` | runs that fail silently |
| App with an AI step, agent | `lifecycle`, `security`, `tests` | what it may do, wrong answers |
| Booking, tickets, events | `lifecycle`, states of one thing | two people, one place |
| WordPress, shop system | `architecture`, `operations` | plugins, changes made live |
| Browser extension | `architecture`, `security` | what it may read |
| No code (Airtable, Zapier, Power Apps) | `business`, `architecture` | who owns the account, limits |
| Game | `architecture`, `performance` by frame | the slowest frame, saving |
| Device, sensors | `operations`, `lifecycle` | updates, no network |
| Infrastructure as code | `architecture`, `operations` | what faces the internet |
| Old code nobody knows | `product`, `start`, `audit` | what still runs |
| Several repositories | `architecture`, `lifecycle` | the calls between them |
| Nothing yet | `blueprint` | the one journey that must work |

## No diagram

- A fact: which port, which version, where is this function. Answer it.
- An order to change code: fix this, rename that, split this file. That is not Cerebro: do it without. "How should we split it?" is a question, so it is.
- A number settles it: "3 orders a minute, do we need a queue?" No, and why.
- One ticket about something the user just said: write it in their tool. `tickets` is for what Cerebro found or planned.
- A chart of sales or users: another tool.
