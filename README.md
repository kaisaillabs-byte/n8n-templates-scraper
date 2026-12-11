# n8n Workflow Templates & AI Agency Creators Scraper

Extract trending **n8n automation templates**, view counts, paid template links, node tech stacks, and **verified AI automation agency / creator profiles** (including external agency websites and bios) for B2B lead generation, integration market research, and workflow discovery.

## What You Get
- **Workflow Demand & Monetization Signals:** `total_views`, `is_paid_template`, `purchase_url`, `node_count`, `node_names`, and `created_at`.
- **AI Automation Agency & Creator Leads:** `creator_name`, `creator_username`, `creator_verified`, `creator_bio`, `creator_websites` (agency/consultant URLs), and `creator_profile_url`.
- **Targeted Filtering:** Search by integration or use case (`ai agent`, `whatsapp`, `hubspot`, `rag`, `supabase`) and filter specifically for paid templates or verified creators.

## Sample Output
```json
{
  "workflow_id": 2465,
  "name": "Build Your First AI Agent",
  "total_views": 99862,
  "is_paid_template": false,
  "node_count": 7,
  "node_names": ["AI Agent", "Chat Trigger", "OpenAI Chat Model", "Window Buffer Memory"],
  "creator_name": "Lucas Peyrin",
  "creator_username": "lucaspeyrin",
  "creator_verified": true,
  "creator_websites": ["https://free.n8n.ac"],
  "template_url": "https://n8n.io/workflows/2465/"
}
```
