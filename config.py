"""
Configuration for the Historica grant-finder bot.
Edit SOURCES and PROJECT_PROFILE freely. No code changes needed elsewhere.
"""

# --- Project profile -------------------------------------------------------
# This is sent to the LLM (Gemini) so it can judge whether a given call is a good fit.
PROJECT_PROFILE = """
Project name: Historica
What it does: Historical document extraction using LLMs (large language models),
with applications in GIS (Geographic Information Systems) workflows, cultural
heritage, and open knowledge communities. We turn historical documents (maps,
archives, records) into structured, machine-readable, geographically-located
data — including AI-assisted extraction pipelines, temporal/historical map
reconstruction, and tools for exploring historical-geographic data.
Team: Small self-funded team of 3 people.
Legal form: Not yet incorporated. Future direction (open-source nonprofit vs.
startup/company) is undecided, so both open-source grants AND startup/SME
funding tracks are currently relevant — do not filter out a call just because
it expects a registered company or expects commercialization/SaaS, but note
in your relevance_note if incorporation or company status seems to be a hard
prerequisite to apply.
Looking for: Grants, open calls, or funding programs in: open-source software
development; digital humanities; AI/LLM applications; GIS/geospatial tools;
open knowledge / open data; cultural heritage digitization; cultural tourism;
creative industries / digital transformation in culture.
Typical funding size needed: anything from small grants (a few thousand EUR)
up to large EU consortium grants (multi-million EUR), since both early-stage
and growth-stage opportunities are relevant right now.
Team capacity note: we are a 3-person team and CANNOT lead or join a large
multi-partner EU consortium alone without external partners (e.g. universities,
museums, archives, cities). Flag clearly any call that structurally requires a
multi-organization consortium to apply.
"""

# --- Fixed sources to check every run ---------------------------------------
# Add/remove entries freely. "check_url" is the page the bot will fetch/search
# for current open calls on that page.
# "applicant_type":
#   "solo"       - a small team/single org can realistically apply alone
#   "consortium" - structurally requires multiple partner organizations
#   "either"     - varies by specific call/track, let the bot judge per-call
SOURCES = [
    {
        "name": "NLnet",
        "check_url": "https://nlnet.nl/foundation/calls.html",
        "notes": "Open source / internet technology. Multiple thematic funds (NGI Zero, etc). Watch for the general open call being paused/reopened.",
        "applicant_type": "solo",
    },
    {
        "name": "NGI (Next Generation Internet)",
        "check_url": "https://www.ngi.eu/ngi-open-calls/",
        "notes": "Includes NGI Zero, NGI Fediversity, etc.",
        "applicant_type": "solo",
    },
    {
        "name": "Horizon Europe Funding & Tenders Portal",
        "check_url": "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/calls-for-proposals",
        "notes": "EU research & innovation calls. Filter for digital/AI/cultural heritage topics.",
        "applicant_type": "either",
    },
    {
        "name": "Open Knowledge Foundation",
        "check_url": "https://okfn.org/en/get-involved/",
        "notes": "Open knowledge / open data grants and programs.",
        "applicant_type": "solo",
    },
    {
        "name": "Prototype Fund (Germany)",
        "check_url": "https://prototypefund.de/en/",
        "notes": "Open source software funding, Germany-based but check eligibility.",
        "applicant_type": "solo",
    },
    {
        "name": "Wikimedia Foundation Grants",
        "check_url": "https://meta.wikimedia.org/wiki/Grants:Start",
        "notes": "Aligns with open knowledge angle.",
        "applicant_type": "solo",
    },
    {
        "name": "Sloan Foundation - Technology",
        "check_url": "https://sloan.org/programs/digital-technology",
        "notes": "Open source / digital infrastructure grants for research tools.",
        "applicant_type": "solo",
    },
    {
        "name": "European Cultural Foundation",
        "check_url": "https://culturalfoundation.eu/grants/",
        "notes": "Possible fit if there's a cultural heritage angle to Historica.",
        "applicant_type": "solo",
    },
    {
        "name": "Schmidt Sciences / Patrick J. McGovern Foundation",
        "check_url": "https://schmidtsciences.org/",
        "notes": "AI for public good / research funding.",
        "applicant_type": "solo",
    },

    # --- EU cultural heritage / creative industries list (added by Anna) ---
    {
        "name": "Horizon Europe – European Cultural Heritage & Creative Industries 2026 (Cluster 2)",
        "check_url": "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-search;callCode=HORIZON-CL2-2026-01",
        "notes": "Opened 12 May 2026, deadline 23 Sept 2026. ~€85.5M total call budget. "
                 "Consortium projects: research, culture, AI, digital heritage, education, creative tech. "
                 "Strong fit for AI-assisted historical GIS, temporal maps, educational infrastructure.",
        "applicant_type": "consortium",
    },
    {
        "name": "HORIZON-CL2-2026-01-HERITAGE-03 – AI Integration in Cultural & Creative Sectors",
        "check_url": "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/horizon-cl2-2026-01-heritage-03",
        "notes": "Opens 12 May 2026, deadline 23 Sept 2026. €12M total call, ~€3.5-4M/project. "
                 "AI innovation in cultural heritage, digitalization, HPC, machine learning, creative industries. "
                 "Very technically aligned with extraction pipelines / temporal reconstruction / map builder.",
        "applicant_type": "consortium",
    },
    {
        "name": "HORIZON-CL2-2027-01-HERITAGE-06 – Sustainable Cultural Tourism",
        "check_url": "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/horizon-cl2-2027-01-heritage-06",
        "notes": "Opened 13 May 2026, deadline 23 Sept 2026. €4.8M/project, €14.5M total. "
                 "Research/innovation improving sustainable cultural tourism and digital transformation. "
                 "Good fit if emphasizing interactive historical tourism maps, regional cultural layers.",
        "applicant_type": "consortium",
    },
    {
        "name": "EIT Culture & Creativity – Innovation Calls",
        "check_url": "https://eit-culture-creativity.eu/calls/",
        "notes": "Multiple rolling calls in 2026, typically €50k-€500k+. Startups and consortia in cultural/creative "
                 "innovation. Supports commercialization, does NOT require open-sourcing the core stack.",
        "applicant_type": "either",
    },
    {
        "name": "EIT Culture & Creativity – Short Innovation Projects",
        "check_url": "https://eit-culture-creativity.eu/calls/",
        "notes": "Open now in 2026, up to €120k/project. Agile innovation projects in AI, cultural heritage, "
                 "media, gaming, digital transformation. Realistic near-term opportunity for map builder / "
                 "AI extraction tooling / educational interfaces.",
        "applicant_type": "either",
    },
    {
        "name": "EIT Culture & Creativity – Education / Upskilling Calls",
        "check_url": "https://eit-culture-creativity.eu/calls/",
        "notes": "Open during 2026, €75k-€150k/course. Training/education programs for creative & cultural "
                 "sectors. Good if creating historian/researcher training around GIS or digital humanities tooling.",
        "applicant_type": "either",
    },
    {
        "name": "EIC Accelerator",
        "check_url": "https://eic.ec.europa.eu/eic-funding-opportunities/eic-accelerator_en",
        "notes": "2026 cutoffs active. Up to €2.5M grant + equity. Deep-tech SMEs with scalable innovation. "
                 "Later-stage target — needs institutional users, SaaS subscriptions, scalable infrastructure.",
        "applicant_type": "solo",
    },
    {
        "name": "Catalyse NEB 2026 – New European Bauhaus Accelerator",
        "check_url": "https://eit-cs.europa.eu/community/new-european-bauhaus",
        "notes": "2026 applications closed Jan 2026, likely annual recurrence — track for 2027. Accelerator + "
                 "ecosystem access. Impact startups combining culture, sustainability, innovation, design. "
                 "Good fit if Historica expands toward public cultural experiences / city-scale visualization.",
        "applicant_type": "either",
    },
    {
        "name": "Interconnected Innovation Ecosystems (HORIZON-EIE-2027-01)",
        "check_url": "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-search;callCode=HORIZON-EIE-2027-01",
        "notes": "2027 cycle. Multi-million consortium funding. Cross-European innovation ecosystem collaboration. "
                 "Fits if Historica becomes infrastructure connecting museums, universities, archives, tourism, "
                 "education — better as a consortium partner than as lead applicant.",
        "applicant_type": "consortium",
    },
    {
        "name": "Creative Europe Calls",
        "check_url": "https://culture.ec.europa.eu/creative-europe/calls-for-proposals",
        "notes": "Multiple active calls through 2026, €200k-€2M+ depending on call. Cross-border cultural/"
                 "creative collaboration. Strong for public-facing historical storytelling, educational "
                 "platforms, exhibitions, tourism layers, documentary integrations.",
        "applicant_type": "either",
    },

    # Add more sources below, same format:
    # {
    #     "name": "Source Name",
    #     "check_url": "https://...",
    #     "notes": "Why this is relevant / what to filter for.",
    #     "applicant_type": "solo" | "consortium" | "either",
    # },
]

# --- Additional free-text search topics --------------------------------------
# Used for the open-ended AI web search pass to catch calls NOT on fixed sources.
EXTRA_SEARCH_QUERIES = [
    "open call grant open source GIS mapping AI 2026",
    "funding open source digital humanities historical documents 2026",
    "grant open data cultural heritage AI extraction 2026",
    "NGI open call open source 2026",
]

# --- Telegram -----------------------------------------------------------------
# Set these as environment variables in Railway (do NOT hardcode tokens here).
# TELEGRAM_BOT_TOKEN
# TELEGRAM_CHAT_ID

# --- Gemini ------------------------------------------------------------
# GEMINI_API_KEY  (env var, set in Railway)
# Flash-Lite is the cheapest current model and is more than capable for this
# extraction/judgment task; switch to "gemini-3.5-flash" if you want stronger
# reasoning and don't mind a slightly higher (still very low) cost.
GEMINI_MODEL = "gemini-3.1-flash-lite"