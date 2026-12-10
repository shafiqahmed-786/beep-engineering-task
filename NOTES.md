What broke: city aliases were case-sensitive, experience ranges used the highest
number instead of the lowest, and dedupe compared company/title/city case-sensitively,
so fresher posts were wrongly dropped and duplicates slipped through.
What I changed: normalised city/company/title comparisons (case + whitespace),
made min_years return the lowest number, kept URL tracking params out of a post's
identity, and added search() plus a FastAPI GET /jobs endpoint (q, city,
fresher_only) returning deduplicated results newest first, with tests.
Threw away / not done: no database, auth or frontend (backend track); not deployed.
