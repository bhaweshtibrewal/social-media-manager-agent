# The founder week: 30 minutes, three posts, written

For one person with a product and no marketing time. You bring the raw material you already have. The agent writes. Numbers on
this page are rules of thumb.

## The 30 minutes

| Minutes | You | The agent |
|---|---|---|
| 0 to 8 | paste the four things below, unedited | sorts them into the table |
| 8 to 12 | answer up to three questions, by voice or in half sentences | asks only for what a post cannot do without |
| 12 to 24 | read three drafts out loud. Change every word you would not say | rewrites once |
| 24 to 28 | check each number against its source | lists each number and where it came from |
| 28 to 30 | put the three into your own scheduler | builds the posting kit, or prints them in order |

**Paste this, as it is:**

1. What you shipped or fixed in the last seven days (commit titles, a changelog, "the thing with the invoices").
2. Three messages from customers or prospects. Names out.
3. One thing you did, decided or refused. Say why.
4. One old post or email you wrote yourself, for your voice.

Nothing shipped? Take a decision. No customer messages? Take the question you were asked most on calls. Four weeks with no
customer messages at all is not a social media problem: talk to five people first.

## The two files that remember

Anybody can write three posts. In week six the hard part is what you have not said yet. Two files hold it, next to each other.

`posts.csv`, one row for each post that went out: `date,platform,series,subject,first_line,result`. The subject is one or two words
you use again, for example "deposits". The result is one number, the same for every row, a week later.

`open.csv`, everything not used yet: `date,kind,subject,text,asked`. The kind is fix, question, decision or number. When a second
person asks the same thing, raise `asked`, do not add a row.

`python3 S/post_memory.py posts.csv --open open.csv` picks three. The rules are rules of thumb:

| Rule | Why |
|---|---|
| Points: how the subject did before, against your usual post on that platform, times how many people asked | Two customers and a good past beat a hunch |
| One of each kind first | A week of three fixes reads like a changelog |
| A subject rests 56 days | You are tired of it long before they are, but not in the same month |
| Unless it earned twice your usual: then 14 days and another side | One strong post is a question your readers want more of |
| A customer question over 14 days old and not picked | They asked a person. Answer them, whether or not it becomes a post |

`--drafts drafts.txt` compares first lines with everything you posted and says when three posts in a row start the same way. It
works on letters, so in any language. It does not see the same idea in other words.

**Starting today:** paste your last ten posts with date and replies. The agent writes both files and shows them before saving.

## From raw material to a post

| Raw material | Becomes | It works only with | Leave out |
|---|---|---|---|
| A fix or a feature | **What we fixed**: the moment it hurt, what you changed, what is different today | who it hurt and one number or a picture | the version number, "we are happy to" |
| A customer's question | **A customer asked**: their words, your honest answer, when the answer is no | their real words (no name, no firm) | your product, unless it is the answer |
| A decision or a mistake | **What I decided**: the choice, what it cost, what would change your mind | a cost you paid | advice to "founders" |
| A number you watch | **One number**: the number, what you expected, what you do now | what you expected before you looked | a chart nobody can read on a phone |
| Something you say no to | **We do not do this**: who asks for it, why not, who does it well | a real place to send them | a sneer at somebody else |

Rotate: one fix, one question, one decision each week. Swap in a number or a no when one is missing. Same three days each week.
Pick days you can keep.

## Three drafts from one invented week

Mira runs a booking tool for dog groomers alone. She pastes: "fixed: reminder went out at 6am for people in the other timezone.
Customer: can I charge people who don't show up? Another one: do you have an app? I turned down a chain with 40 shops on Tuesday,
they wanted a custom contract."

**Monday, what we fixed**

> A groomer in Lisbon got a call from an angry client at 6:10 in the morning.
>
> Our reminder had woken her up. The shop was set to one time zone, the client's phone to another. I had only ever tested with
> both in the same city.
>
> Reminders now go out between 9:00 and 19:00 where the client is. If we do not know where that is, we use the shop's time.
>
> If you send texts to customers: look at the earliest one you sent last week. Mine was 5:55.

Numbers: 6:10 (customer's message), 9:00 to 19:00 (settings, live since Friday), 5:55 (message log, Mira checks). Names: none.

**Wednesday, a customer asked**

> "Can I charge people who don't show up?"
>
> Yes, if they knew before they booked. Put it on the booking page, above the button, in one line: "Cancel by 18:00 the day before.
> After that it is $20."
>
> Not after the fact. I have seen that turn one lost hour into a one-star review.
>
> The groomers I talk to who do this say the money matters less than the line. People cancel in time because they have read it.
>
> What does your line say?

To check with Mira before it goes out: has she really seen that review, and how many groomers said it? If the answer is "one", the draft says one.
Charging for a missed visit has rules that differ by country: this is a post, not legal advice.

**Friday, what I decided**

> On Tuesday I said no to 40 shops.
>
> A chain wanted a contract of their own, a named contact and three features nobody else has asked for. It would have been my
> largest customer by far.
>
> It would also have been my only customer. I am one person. Every week I would have built for them, and the 140 shops that pay me
> today would have waited.
>
> If five chains ask for the same three things, I will think again. So far it is one.

Cost paid: the largest customer. What would change her mind: five asking for the same.

## Before it goes out

- Say the first line to someone. If they do not ask "and then?", start one sentence later.
- Every number has a source you opened today. Every quote was really said.
- A customer who could recognise themselves has said yes, or the detail goes.
- `utm_check.py` for the links, `post_kit.py` when a week has pictures.

## Once a month: ten minutes with your own log

The same `posts.csv`. Pick one result and keep it: replies from people you want to reach, profile
visits or sign-ups. Not views.

`python3 S/series_check.py posts.csv`

It uses the median, because one lucky post makes a weak series look strong. It says keep, too few to judge, lucky or drop.

| It says | You do |
|---|---|
| KEEP | nothing. Resist improving it |
| LUCKY | write twice more about the subject of that one post, not in that format |
| DROP | stop it today. Put the slot to the series with the best median |
| TOO FEW | go on until four posts |

Every series on one platform under 1 for three months: leave that platform. Two done well beat four done badly.
