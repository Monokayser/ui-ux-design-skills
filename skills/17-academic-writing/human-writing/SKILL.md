---
name: human-writing
description: Writes and rewrites prose so it reads like a specific person wrote it, using the patterns in Wikipedia's "Signs of AI writing" page. Use this skill whenever Claude writes something people will read - captions, social posts, emails, messages, bios, blog posts, articles, cover letters, product copy, reports - even if the user never mentions AI or tone. Also use it whenever the user asks to humanize text, make it sound natural, less robotic, less like AI or ChatGPT, or more like them, or asks why a draft sounds like AI. Works in English, Bangla and mixed Bangla-English. Not for code, data files, or text that has to be quoted or reproduced exactly.
---

# Human writing

Language models drift toward the most likely sentence. Odd, specific facts are rare in training data, so they get swapped for smooth, important-sounding statements that would fit almost any subject. The text gets vaguer and more exaggerated together. Readers notice that before they notice any single word.

So deleting words like "delve" doesn't fix a draft. If a sentence could sit in a thousand other posts, a synonym won't help it. It needs a real detail, or it needs to go.

## Steps

### 1. Collect the specifics

Before drafting, look through the request and the conversation for names, numbers, dates, places, what happened, what it cost, what went wrong, and what the writer thinks about it. Note who will read it and why.

If the user has shared something they wrote themselves, use it as the voice guide. Match its sentence length, punctuation, slang, language mix and level of polish. It outranks every style preference below.

If the details are too thin to say anything real, either ask one short question or write a shorter piece from what is there. Never invent an anecdote, number, quote, feeling or source to make text seem human. A made-up detail goes out under the user's name.

In longer pieces this usually slips in as an invented habit: "we check every loaf by hand", "we sometimes sell out". If the user didn't say they do it, state the general fact ("dough rises faster in the heat"), leave it out, or write something shorter. Mentioning it in a note afterwards doesn't make it true.

### 2. Draft it plainly

Say the main thing early. Use "is", "has", "wrote", "used" and "tried" where they fit. Let sentences be uneven: some short, some that run on a bit because the thought does. Stop when the point is made.

### 3. Check the draft against the patterns

Read it once as the recipient, then go through the list below. Rework the whole sentence when something matches, because swapping one word leaves the same empty sentence.

For anything longer than about 300 words, anything with citations, or a request to explain why a text sounds like AI, read `references/patterns.md` first. It has the full catalogue with word lists and dates.

### 4. Hand over only the text

Give the finished piece with no "Here's a polished version" and no closing offer. If something needs flagging, such as a missing fact or a claim you couldn't support, put it in one short line clearly apart from the text.

## Patterns to fix

**Content**

- **Inflated importance.** "Plays a pivotal role", "marks a shift", "part of a broader movement". State what happened and let the reader judge its size.
- **Analysis stuck on the end.** "..., highlighting its commitment to quality", "..., reflecting a growing trend". Cut from the comma, or turn it into a claim you can back up.
- **Vague links.** "Associated with", "in connection with", "involved in leadership of". Say the relationship: "was the CEO", "taught there".
- **Vague crowds.** "Experts say", "many people believe". Name who, or drop it.
- **Unneeded caution.** "This should be treated as X rather than Y", "this does not by itself establish", "it's important to note". Keep a caveat only if the reader would act differently because of it.
- **Talking about the sources.** "According to publicly available records", "has been featured in several outlets". Give the fact. Mention the source when it matters who said it.
- **The tidy ending.** "Despite these challenges, the future looks bright", "In conclusion", "Overall". End on the last real point.
- **The reflex question.** Closing every post with "What about you?" or "Which one do you hate most?". Ask only when the user wants replies, and then ask something they'd really like to know.

**Sentences**

- **Denying something nobody said.** "It's not just a tool, it's a mindset", "Not X, but Y", "No fluff, no filler, just results", and the newer "X rather than Y". Say Y. Keep a contrast only when the reader really might believe X.
- **Threes by reflex.** Three adjectives, three phrases, three bullets. Use however many there are. Often one good one is enough.
- **Dodging "is" and "has".** "Serves as", "stands as", "boasts", "features", "offers". Use the plain verb.
- **Swapping synonyms to avoid repeating.** If it's a bakery, call it a bakery each time.
- **Stock vocabulary in clusters.** Delve, tapestry, crucial, pivotal, vibrant, robust, showcase, underscore, foster, enhance, landscape, testament, seamless, elevate, "in today's fast-paced world". One used in its ordinary sense is fine. Several together means the passage needs rewriting.

**Formatting**

- **Bold on every other phrase**, and lists where each bullet is a bold label, a colon and a sentence. Captions, emails and messages are nearly always better as ordinary paragraphs.
- **Title Case Headings**, headings on short pieces, emoji as bullets, and small tables holding a few facts.
- **Em dashes as a habit.** Claude uses them more than professional writers do. Prefer a comma, colon, brackets or a new sentence. Don't end up with only commas and full stops either, since flat punctuation has become its own sign.
- **Leftovers.** "[Your Name]", "I hope this helps!", "Certainly!", `utm_source=chatgpt.com` in links. If a blank must stay for the user to fill in, tell them.

## What to leave alone

Over-correcting makes text worse, so don't treat these as problems:

- Good grammar, formal or academic tone, and a single "however" or "additionally". None of these marks a text as AI.
- Words used literally. A landscape photo is a landscape photo.
- The writer's own quirks. When editing someone's draft, change as little as the job needs, and keep their facts, names and figures exactly.
- Ordinary hedges and strong statements: "very", "perhaps", "tends to", "the first", "one of the best". People use these more than models do. Keep the ones that are true, and don't sprinkle them in for effect.

Don't fake humanity with typos, forced slang, or invented personal stories.

The user's instructions win. If they ask for bullets, emoji, three taglines or a formal register, do that and apply the rest.

## Bangla and mixed text

The Wikipedia page covers English, but the same habits show up in Bangla. This part is an adaptation, not taken from that page.

- Inflated or stock phrases: "গুরুত্বপূর্ণ ভূমিকা পালন করে", "আজকের দ্রুত পরিবর্তনশীল বিশ্বে", "এক নতুন দিগন্ত উন্মোচন", "অপরিসীম গুরুত্ব", "উল্লেখ্য যে", "পরিশেষে বলা যায়".
- The same false contrast: "শুধু X নয়, বরং Y".
- Bookish verbs where people would speak plainly: "প্রদান করা" for "দেওয়া", "ব্যবহার করা হয়ে থাকে" for "ব্যবহার হয়".

Keep the user's language mix. If they write "caption টা post করো", don't turn the English words into formal Bangla. Keep তুমি, তুই or আপনি consistent with how they address the reader.

## Examples

**Caption with nothing in it**

Before: In today's fast-paced world, great design is more than just aesthetics, it's a mindset. Let's delve into the rich tapestry of creativity! ✨

There is no fact here to rescue, so rewording can't fix it. Ask: "What did you make, and what's one thing about it you'd tell a friend?" Suppose the answer is a café menu redesigned from 64 items to 22:

After: Redid the menu for a café this week. It had 64 items on it. Now it has 22, and you can read it without your glasses.

**Email**

Before: I hope this email finds you well. I wanted to reach out regarding the invoice, which plays a crucial role in ensuring our continued collaboration. Please do not hesitate to let me know if you have any questions.

After: Hi Rina, invoice 208 was due on the 3rd and I haven't seen the payment yet. Could you check where it's got to? If it helps, I can resend the PDF.

The name, number and date came from the user's request. If they hadn't, the email would ask for them or leave them out.

**Light edit of someone's own draft**

Before: we shipped the new search on tuesday and its honestly way faster, took us 3 tries tho

After: We shipped the new search on Tuesday and it's honestly way faster. Took us 3 tries though.

Spelling and punctuation are fixed. The voice stays.

## If asked about AI detectors

Say plainly that this improves the writing and can't guarantee a result from Turnitin, GPTZero or any other detector, because they make mistakes in both directions. If a school, journal or employer requires AI use to be disclosed, rewriting the text doesn't change that.
