# Stuff Picker

Helps an e-commerce seller spot new, interesting products to sell by surfacing well-performing posts from Instagram accounts that sell products.

## Language

### Sources

**Source Account**:
An Instagram Business or Creator account that sells products and is on the Watchlist.
_Avoid_: Seller account, shop, competitor, target

**Watchlist**:
The hand-maintained list of Source Accounts the seller wants monitored.
_Avoid_: Account list, follow list

**Account Status**:
Whether a Source Account could be read on its last check, and if not, the plain-language reason (not a Business account, not found, and so on).
_Avoid_: Error, health

### Filtering

**Criterion**:
A single condition a post must meet, such as a minimum like count, comment count, Engagement Rate, or a maximum post age.
_Avoid_: Rule, condition, threshold

**Filter**:
The set of Criteria applied together; a post passes only if it meets every Criterion.
_Avoid_: Query, search

**Engagement Rate**:
A post's likes plus comments, divided by its Source Account's follower count.
_Avoid_: Engagement, ER

### Runs

**Run**:
One check of every Source Account on the Watchlist, recorded along with each post's like and comment counts at that moment.
_Avoid_: Scan, scrape, job, crawl

**New**:
A Product Candidate that no earlier Run showed.
_Avoid_: Unseen, fresh, latest

### Team

**Team Member**:
A person on the seller's team who reviews Product Candidates; each has their own Feed, Shortlisted and Dismissed marks.
_Avoid_: User, teammate, staff

### Results

**Product Candidate**:
A post that passes the Filter; one post is one candidate, reviewed by a person.
_Avoid_: Lead, hit, result, product

**Feed**:
A Team Member's Product Candidates that they have not yet Reviewed.
_Avoid_: Inbox, timeline, results

**Reviewed**:
The state of a Product Candidate a given Team Member has Shortlisted or Dismissed; it leaves that Team Member's Feed only, not anyone else's.
_Avoid_: Seen, viewed, read, processed

**Shortlisted**:
A Product Candidate a Team Member has marked as a product they might sell. Each Team Member's mark is their own.
_Avoid_: Favourite, starred, saved

**Dismissed**:
A Product Candidate a Team Member has marked as not worth pursuing, for themselves only.
_Avoid_: Rejected, hidden, deleted

**Shortlist**:
All Product Candidates Shortlisted by at least one Team Member, visible to the whole team and narrowable to one Team Member's picks.
_Avoid_: Favourites, wishlist
