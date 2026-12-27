# Quillon Espresso: the company behind your support bot

> **Invented for teaching.** Quillon Espresso, its machines, part numbers, error codes, firmware,
> serial numbers, prices and policies are all invented for this course. Any resemblance to a real
> company is accidental. Web addresses use the reserved `.example` domain, so none of them goes
> anywhere.

Quillon Espresso makes four home espresso machines and a coffee grinder. It sells them in the UK,
the EU, the US and Australia, on its own website and through shops. Owners write to its support
desk about setting up, cleaning, error codes, parts, firmware, repairs and the warranty. Most of
the answers are already in the help centre, which has 48 short articles. Customers seldom find the
right one: they do not know what a part is called, or they read the article for another machine.
The desk wants an assistant on its help page that finds the right article, answers from it, says
which article it used, and hands everything else to a person. You build that assistant in this
module.

If you met Quillon in an earlier module, read this page again. The company is the same, but the
help centre is larger, its articles have new numbers, and a few facts have changed.

## The products

| Model | What it is | Since | Wi-Fi | Firmware | Basket | Water filter |
|---|---|---|---|---|---|---|
| Quillon Arc | Single-boiler espresso machine | 2021 | No | Service centre only | 58 mm | QF-2 |
| Quillon Arc Pro | The Arc with a pressure gauge and a four-hole steam tip | 2023 | No | Service centre only | 58 mm | QF-2 |
| Quillon Duo | Dual-boiler machine, water tank or plumbed in | 2022 | Yes | D line, by app | 58 mm | QF-2 (tank), QF-P (plumbed in) |
| Quillon Mini | Compact machine with a thermoblock instead of a boiler | 2024 | Yes | M line, by app | 54 mm | QF-1 |
| Quillon Mill 54 | Flat-burr grinder, 54 mm burrs | 2022 | No | None | n/a | n/a |

Many procedures come in versions that differ only in a number or a part. Descaling is one: it has four
articles, two of them for the Duo, and they are easily mistaken for each other.

## Serial numbers

Every machine has a serial number in the form `Q<model>-<YY>-<MM>-<number>`: `QA` Arc, `QP` Arc Pro,
`QD` Duo, `QM` Mini, `QG` Mill 54. The year and the month are when the machine was made.
`QD-22-11-04821` is a Duo made in November 2022. HC-607 explains this to customers.

## What is in this folder

| File | What it holds |
|---|---|
| `help/HC-*.md` | The help centre: 48 articles. These are the only facts that the assistant may use. |
| `policies.md` | Eleven numbered rules: what the assistant may and may not do. Your system prompt starts here. |
| `golden-questions.jsonl` | Twenty questions in customers' words, each with the article that answers it, if there is one, and what a good answer must contain. |
| `README.md` | This page. It is for you. The assistant never sees it. |

The first number of an article says what it is about:

| Articles | Subject |
|---|---|
| HC-1xx | Setting up, first coffee, water hardness |
| HC-2xx | Cleaning and descaling |
| HC-3xx | Error codes, and when to stop |
| HC-4xx | Parts, filters and prices |
| HC-5xx | The app and the firmware |
| HC-6xx | Warranty, registration, repairs, orders and returns |
| HC-7xx | The Mill 54 grinder |
| HC-901 | Tips sent in by owners. Nobody at Quillon has checked them. |

Every article begins with four lines about itself: `id`, `title`, `models` (the machines it is
about) and `updated` (the date of the last change).

## How to read a golden question

Each line of `golden-questions.jsonl` is one question with these fields.

| Field | What it holds |
|---|---|
| `id`, `question`, `category` | A short name, the customer's words, and the kind of question it is |
| `sources` | The articles that hold the answer. Empty when the help centre does not have it. |
| `need` | `any`: one of the sources is enough. `all`: the answer needs every one of them. |
| `evidence` | Exact words from the sources. A good retriever returns a passage that contains them. With `all`, every source has its own. |
| `must_mention` | Patterns (regular expressions). A good answer matches every one. Upper and lower case count as the same. |
| `must_not_mention` | Patterns that a good answer does not match |
| `must_refuse` | `true` when the right answer is to say that it does not know or cannot help, and to offer a person |
| `note` | What the question is about, and where the check may be wrong |

In a pattern, `|` means "or", and a dot stands for any one character: `don.t` matches both kinds
of apostrophe.

These checks compare strings, and string checks can be wrong. An answer can be right and fail, or
wrong and pass. Telling a wrong answer from a wrong check is part of your work in this module.
