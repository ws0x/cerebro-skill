# Product

**Answers:** what can people do with this today, and what is only half there?

For an owner, a buyer, a new product person, or anyone about to rewrite it. It shows what the product does, not how.

**Start with** `python -I "SKILL/scripts/leads.py"`: pages, routes, commands and screens are the ways in, and every one of them should end up somewhere in this picture.

**Then find what limits them:** roles and permissions, flags and settings that switch things off, plans and prices, menus (a page no menu leads to), empty states, "coming soon", handlers that return nothing.

**Draw**
- A zone for each kind of person: visitor, customer, staff, admin, another program. Take the kinds from the permission checks.
- A card for each thing they can do, starting with a verb, in their words: "Book a room", not "BookingController". The proof is the line that handles it, not only the page.
- 12 to 30 cards. Group small ones: "Edit own profile, password and picture".
- Dashed: switched off, half built, or no way to reach it. Say which on the card.
- A table "Not what you might expect": what a name, menu or website promises and the code doesn't do.

**For a rewrite or a move,** make the table the list to compare with: thing, who uses it, keep, change or drop. Leave the last column open for the owner. That is their decision.

**Saving names what is left out.** It lists ways in that no proof line covers. Read that list: some are helpers, some are the feature everyone forgot.

**Easy to get wrong:** counting a button without a handler as a feature, forgetting what happens without a screen (mails, exports, jobs, an API others use), taking the website's word for it.
