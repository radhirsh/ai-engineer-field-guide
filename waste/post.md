![Whose hand touches it next?](IMG/cover.png)

> **TL;DR.** One ordinary weekend, my family threw fish bones, a broken mirror, banana peels and everything else into one dustbin without a second thought. A few days later I met the woman who sorts that waste by hand, and saw what it does to her body. This post is about her, about why we AI engineers keep building for the top of the pyramid, and about a few small, cheap things we could build for the people at the bottom. I don't have all the answers. I'm asking for help.

## A very good fish curry

Last weekend my brother-in-law and I had the tastiest fish curry and fish fry. We ate, watched a movie and, like every family, scraped the fish bones off our plates straight into the dustbin.

The next morning a mirror in the house broke. Without any hesitation, we put the pieces into a carry bag and dropped it in the same dustbin. Then the banana peels. Then anything that smelled bad, or that I felt disgusted to touch. If I didn't want to touch it, it went in the bin.

That's the deal we all make with the dustbin: **once it's in there, it's not my problem.**

![Movie night, then everything into one bin](IMG/fishcurry.png)

A van comes every morning at 7 or 8 and takes it all away. I never thought about what happens next.

## The thought that hit me at my desk

A few days later I was at the office, in the middle of work, and out of nowhere I thought:

*Where did that broken glass go?*

Someone opens that bag. In our area it's an elderly woman who splits the waste by hand: what can be sold, what is wet, what is dry. She doesn't know there is broken glass in a carry bag. She doesn't know there are fish bones mixed in with the vegetable peels. Her hands go in first.

The glass can cut her hand. The fish bones can prick her fingers. And I had put both there without a single thought.

![The thought at my desk, and the bag she opens next morning](IMG/realize.png)

## I went to meet her

I couldn't stop thinking about it, so I went and met her. She let me visit her home.

What I saw stayed with me. Her body had wounds. Her skin had allergies, rashes and infections. She has many health problems, and she still does this work every single day, cleaning up after people like me who never once thought about her.

To me, she is like a god doing this job. And we keep making it harder for her:

- **Children's diapers go into the food waste.** Someone has to separate them by hand.
- **Broken glass, blades and medicines go into ordinary carry bags.** Nothing tells her it's dangerous.
- **Wet and dry waste are mixed together**, so everything is wet, smelly and harder to sort.

We are the educated ones. We have degrees. And we still don't know, or don't care, how to separate our own waste.

## "Segregation is a waste of time"

In many Indian families, segregating waste is treated as a waste of time. Three bins feel like a burden. Wrapping glass in newspaper feels unnecessary.

But that time doesn't disappear. **We just hand it to someone else, along with the risk.** Every minute we save by not separating, someone spends with bare hands.

There is also a silent economy here. The plastic, iron and metal she pulls out can be sold, and that income matters to her family. So the work goes on quietly, while the diseases build up quietly too.

## Where is AI in all this?

I'm an AI engineer, and this question has been bothering me:

**Everywhere, AI is about advancement.** Faster code, smarter chatbots, better ads, bigger models. But who is building for garbage collectors, drainage cleaners and waste sorters?

I haven't seen many software teams working on their problems. They are not "customers". They don't download apps. They don't appear in anyone's market-size slide. So nobody builds for them.

My first idea was a pair of smart gloves: rechargeable, with a sensor and AI that warns "sharp object" before her hand touches it. Then I was honest with myself: that's expensive, it's hard to build, and the people who need it most could never afford it.

So I started thinking smaller and cheaper.

## Ideas that could actually work (and cost almost nothing)

None of these are finished products. They are starting points, and I'd love your feedback.

### 1. "Which bin?" for every household, in our own languages

Most of the problem starts at home, before the waste ever reaches her. A simple phone app or WhatsApp bot:

- Point the camera at an item, or just say "broken mirror" in Telugu, Hindi or Tamil.
- It tells you **which bin** (wet, dry or hazardous) and **how to pack it safely**: "Wrap glass in newspaper and write SHARP on it."
- Small open vision and speech models can run on a phone today. There's no expensive hardware involved.

The AI isn't the hard part. Making it as easy as sending a WhatsApp message is.

![Ask before you throw: three bins and one red label](IMG/whichbin.png)

### 2. A "danger inside" signal

Something as simple as a red sticker or a red bag for sharp and hazardous waste, so the person opening it knows *before* her hand goes in. AI can help by reminding a household, the moment they log broken glass in the app, to use the red bag.

### 3. An open dataset of Indian household waste

This is the gap I can most realistically help close. Most waste-sorting datasets come from other countries. Indian waste looks different: multi-layer chips packets, coconut shells, temple flowers, diapers wrapped in newspaper. Without our own data, any model will fail on our dustbins.

An open, community-built image dataset (collected with consent, with no faces and no addresses) would let anyone in India build sorting tools, from apps to recycling-plant robots.

### 4. Feedback for apartment communities

When the collector notices mixed waste or unwrapped glass, she takes a quick photo. The model tags the problem and the apartment association gets a weekly "segregation score". There's no shaming of individuals, just a nudge for the whole community. People change faster when their neighbours are watching.

### 5. Health access, not health diagnosis

I'm not going to pretend an app can treat skin infections. But a simple voice bot could connect sanitation workers to free health camps, government schemes and nearby clinics, in their own language, without any reading or forms.

### 6. The non-AI part we can do today

Not everything needs AI:

- Wrap broken glass in thick newspaper or cardboard and write **SHARP** on it.
- Wrap diapers and sanitary waste separately and mark them.
- Keep wet waste (fish bones included) in a closed bag, apart from dry waste.
- Give your waste collector gloves, water and respect. Ask how she's doing.

## Why I'm writing this

I call myself a responsible AI engineer. If responsible AI only means bias tests and model cards for software that serves people who already have everything, that's not enough.

I want Indian engineers, students, startups and colleges to build for the people who keep our streets clean. The tools are already cheap: open models, phone cameras, WhatsApp. What's missing is people who care enough to start.

**So I'm asking you:**

- Are you already working on waste management, sanitation or worker safety? Tell me. I want to help.
- Do you know NGOs, municipal teams or waste-picker groups who'd want a tool like this? Connect us.
- Would you contribute images to an open Indian household-waste dataset, or help build the "Which bin?" bot?

Drop a comment. If enough of us are interested, I'll start the open-source project and share it here.

And tonight, before you throw something into the dustbin, think for one second about whose hand will touch it next. 🙏
