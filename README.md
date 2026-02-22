# sharedspace-v1

**SharedSpace**          

**Version:** 1.0 (February 2026)  
**Author:** Sandesh Bhandari

***

SharedSpace is a serious, privacy-focused matchmaking platform that connects people only when mutual compatibility exceeds 90%.
No swiping. No browsing. No endless scrolling.
One-time $29 payment unlocks mutual matches (double-blind reveal).
Built for real connections, not engagement addiction.
Core features (in dev):

High-threshold vector matching engine
Magic link auth + Supabase backend
Stripe one-time payments
Resend emails
Realtime chat post-unlock

Designed to fix what's broken in modern dating.

Open source (MIT).

***
Frontend live at: https://sharedspace.one
***

### High-Level Stack Overview
- **Frontend Hosting** → GitHub Pages (static: index.html + onboarding.html)
- **Database + Auth + Realtime + Vectors** → Supabase (PostgreSQL + pgvector extension + built-in auth + realtime)
- **Matching Engine / Vector Processing** → Python (FastAPI) microservice
- **Email Notifications** → Resend (custom SMTP for branded magic links + match alerts)
- **Payments** → Stripe (one-time $29 checkout + webhook for unlock)
- **Hosting for Python service** → Railway (~$5/mo hobby plan)
- **OpenAI/Gemini** → For generating embeddings (via API calls from Python service)

### Architecture Flow Diagram 

```
User (browser) 
  ↓ (HTTPS)
GitHub Pages (static frontend: landing + onboarding)
  ↓ Magic link click → redirect
Supabase Auth (magic links / OTP)
  ↓ Session token
Frontend → Supabase JS client (onboarding data save to profiles table)

Onboarding complete
  ↓ Insert profile + generate embedding (frontend calls Python API or background)
Python FastAPI (Railway)
  ├── Receives profile data / triggers embedding
  ├── Calls OpenAI/Gemini → generate vector embedding
  ├── Upserts embedding to Supabase profiles table (pgvector column)
  └── Cron/job or webhook → runs matching:
      - Query Supabase with cosine similarity (>90% mutual)
      - Insert match row if mutual

Match found (mutual >90%)
  ↓ Supabase insert → triggers realtime + edge function (optional)
Resend → sends "You have a match!" email to both users
  ↓ User clicks → pays $29 (Stripe checkout)
Stripe Checkout → redirects back
  ↓ webhook to FastAPI
FastAPI → verifies webhook → updates match.is_unlocked = true in Supabase

Both paid & unlocked
  ↓ Supabase Realtime subscription
Frontend chat channel (match-specific) → postgres_changes INSERT on messages table
  → Real-time messages appear (no polling)

All data (profiles, embeddings, matches, messages, payments) lives in Supabase tables with RLS for security.
```

***

### Components Breakdown

1. **Supabase (Core – Free tier sufficient at launch)**
   - PostgreSQL database
   - pgvector extension: store embeddings in `profiles.embedding` column (vector(1536) or whatever dim OpenAI uses)
   - Auth: Magic links (passwordless) – send via Supabase default or custom Resend SMTP
   - Realtime: Enable on `messages` table → subscribe to INSERTs filtered by match_id
   - Row Level Security (RLS): Enforce user can only read/write own profile/messages
   - Tables (from your schema.sql):
     - users (auth.users – auto-managed)
     - profiles (id, data fields, embedding vector)
     - matches (user1_id, user2_id, similarity_score, is_unlocked)
     - messages (match_id, sender_id, content, timestamp)
     - payments (match_id, user_id, stripe_session_id, status)

2. **Python FastAPI Microservice (Railway)**
   - Framework: FastAPI (async, auto docs at /docs)
   - Endpoints (core ones):
     - POST /embed → generate & upsert embedding for new profile
     - POST /match → trigger matching run (cron or on-demand)
     - Webhook /stripe → handle checkout.session.completed → unlock match
     - Possibly /notify → manual trigger Resend emails
   - Dependencies: supabase-py, openai (or google-generativeai), resend-py, stripe, fastapi, uvicorn
   - Runs as single service (~$5/mo on Railway hobby)
   - Env vars (set in Railway dashboard):
     - SUPABASE_URL
     - SUPABASE_SERVICE_KEY (for admin access)
     - OPENAI_API_KEY (or GEMINI)
     - RESEND_API_KEY
     - STRIPE_SECRET_KEY
     - STRIPE_WEBHOOK_SECRET

3. **Resend**
   - Handles all outbound emails: magic links (branded), match notifications
   - Integrate: Set as custom SMTP in Supabase Auth settings OR call Resend API directly from FastAPI

4. **Stripe**
   - One-time payment only ($29)
   - Flow: Frontend → Stripe Checkout session → redirect success → webhook to FastAPI
   - Webhook verifies signature → updates Supabase match row

5. **Railway**
   - Deploys FastAPI from GitHub repo (backend/ folder)
   - Auto-builds with requirements.txt
   - Exposes public URL (e.g. https://sharedspace-backend.up.railway.app)
   - Set PORT env if needed (FastAPI defaults to 8000)

---

### Key Security / Best Practices
- Never commit .env or keys
- Use Supabase service_role key ONLY in backend, not frontend.
- RLS on all tables: profiles only editable by owner, matches/messages scoped to participants
- Rate-limit matching runs to avoid high OpenAI costs
- Log errors (add Sentry)

