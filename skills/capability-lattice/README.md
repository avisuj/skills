# Capability lattice

**A deep dive on one company: a function-by-function map of where AI on top of ERP and CRM can help, ranked into concrete scenarios with buyers, roadmap features and dollar impact.**

## Why I use it

Generic "AI can help you" pitches don't land. A lattice starts from what the company itself has said it's trying to do, maps those priorities against the Dynamics 365 features Microsoft has actually shipped or announced, and ranks the scenarios worth a conversation. Every scenario traces back to a cell on the map and to an initiative the company named, which is what makes it credible in front of a customer.

I run it on the account that came out on top in the [play researcher](../account-play-researcher/), usually before a discovery meeting or an executive briefing. Running it again later shows what moved since last time.

## Ask it

- "Build a capability lattice for Acme Health"
- "AI opportunity map for contoso.com"
- "What are the D365 use cases for Fabrikam?"

## What you get

- A **company context block**: industry, revenue, size, ERP and CRM, Microsoft footprint, live signals, top three priorities with sources
- The **lattice**: business functions down the side, AI capability areas across the top, each cell rated high / medium / low, with ★ where a roadmap feature exists
- A **prioritized scenarios** table: who it's for, what they want to do, the D365 feature and its roadmap ID, the matching play, impact, difficulty, an estimated dollar value with how it was calculated, and buyer contacts
- The complete structured YouSpot store record, published after scenario validation. A summary note and Excel workbook are optional on request (start Excel from the blank [template](templates/capability-lattice-template.xlsx)).
- A dated `Capability Lattice` note in your YouSpot, connected to the company

Contacts and internal notes stay out of anything customer-facing.

## What it needs

- YouSpot
- Your playbook in the [shared plays record](../shared/)
- Web search
- Microsoft's release communications (roadmap) connector, so features are verified rather than remembered
- ZoomInfo, optional, for firmographics and contacts

## Make it yours

The `profile` record holds your **loaded rates table** (cost per role level), which the dollar estimates use. 

Company name, brand and roadmap focus come from [`ORG.md`](../shared/ORG.md); edit it for your company.
