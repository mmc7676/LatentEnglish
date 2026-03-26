# Specialization packs

## Table of contents

- [Design rule](#design-rule)
- [Required pack fields](#required-pack-fields)
- [Seed catalog from the uploaded Maxey registries](#seed-catalog-from-the-uploaded-maxey-registries)
- [Core and control packs](#core-and-control-packs)
- [Model, prompting, and latent-space packs](#model-prompting-and-latent-space-packs)
- [Language and multimodal packs](#language-and-multimodal-packs)
- [Cloud and deployment packs](#cloud-and-deployment-packs)
- [Web engineering packs](#web-engineering-packs)
- [Research and domain packs](#research-and-domain-packs)
- [Missing but required production packs](#missing-but-required-production-packs)
- [Mapping rule](#mapping-rule)
- [When to use `scripts/seed_pack_catalog.py`](#when-to-use-scriptsseed_pack_catalogpy)

## Design rule

A specialization pack is a bounded overlay that extends one or more permanent core roles. It can add:

- domain ontology
- capabilities
- approved tools
- approved knowledge sources
- validators
- output schemas
- anti-patterns
- memory ACL adjustments
- provenance rules

A specialization pack is **not** a permanent role.

## Required pack fields

Every pack must define:

- `specialization_id`
- `title`
- `domains`
- `extends_core_roles`
- `adds_capabilities`
- `approved_tools`
- `knowledge_sources`
- `required_validators`
- `memory_policy`
- `output_contract`
- `constraints`
- `source_agents`

## Seed catalog from the uploaded Maxey registries

### Core and control packs

- `core-orchestration-pack`: derived from `Maxey0`, `Maxey1`, `Maxey2`; orchestration, latent routing, simulation, coordination traces.
- `time-and-observability-pack`: derived from `Maxey690`, `Maxey691`; timing, schedule logic, snapshot auditing.
- `ops-governance-pack`: derived from `Maxey720`, `Maxey721`; program management and corpus curation.

### Model, prompting, and latent-space packs

- `llm-architecture-pack`: derived from `Maxey6`â€“`Maxey12`, `Maxey22`, `Maxey35`â€“`Maxey40`; model efficiency, selection, LLM development, tokenization, transformer variants, mixture-of-experts.
- `prompt-and-reward-pack`: derived from `Maxey23`, `Maxey24`, `Maxey25`; prompt design, reward logic, evaluation objectives.
- `latent-space-pack`: derived from `Maxey13`â€“`Maxey21`; latent diffusion, reasoning, exploration, folding, interpretation, sampling, intrinsic-dimension analysis.

### Language and multimodal packs

- `text-nlp-pack`: derived from `Maxey28`â€“`Maxey32`, `Maxey41`; text analysis, classification, processing, translation algorithms.
- `speech-voice-pack`: derived from `Maxey26`, `Maxey27`, `Maxey33`, `Maxey43`; speech synthesis, transcription, TTS, voice detection.
- `multimodal-generation-pack`: derived from `Maxey11`, `Maxey34`; SVG-oriented LLM work and text-to-image generation.
- `vector-memory-pack`: derived from `Maxey42`; vector database and memory retrieval patterns.
- `transfer-learning-pack`: derived from `Maxey37`, `Maxey38`; transfer learning and RL transfer.

### Cloud and deployment packs

- `deployment-platform-pack`: derived from `Maxey640`â€“`Maxey644`; local dev orchestration, CI/CD, artifact publishing, HF deployment.
- `aws-cloud-pack`: derived from `Maxey647`â€“`Maxey649`; S3/CloudFront, ECS/Fargate, Lambda/API GW.
- `azure-cloud-pack`: derived from `Maxey3`, `Maxey4`, `Maxey5`, `Maxey650`â€“`Maxey652`; Azure architecture, integration, SWA, AKS, Functions.
- `gcp-cloud-pack`: derived from `Maxey653`â€“`Maxey655`; Firebase Hosting, Cloud Run, GKE.
- `alibaba-cloud-pack`: derived from `Maxey656`, `Maxey657`; OSS hosting, SAE/Function Compute.
- `oracle-cloud-pack`: derived from `Maxey658`, `Maxey659`; OCI Object Storage/API Gateway, OKE.

### Web engineering packs

- `frontend-framework-pack`: derived from `Maxey670`, `Maxey674`, `Maxey677`, `Maxey678`, `Maxey679`; React, Next.js, Angular, Vue, Svelte.
- `js-runtime-backend-pack`: derived from `Maxey672`, `Maxey673`, `Maxey687`, `Maxey688`; Node.js, Express, NestJS, Fastify.
- `build-tooling-pack`: derived from `Maxey675`, `Maxey676`; Vite and Webpack.
- `visualization-pack`: derived from `Maxey671`, `Maxey680`; Three.js and D3.
- `testing-pack`: derived from `Maxey682`, `Maxey683`, `Maxey684`; Jest/RTL, Playwright, Cypress.
- `data-api-pack`: derived from `Maxey681`, `Maxey685`, `Maxey686`, `Maxey689`; Redux Toolkit, GraphQL/Apollo, Prisma/ORM, TypeScript type systems.

### Research and domain packs

- `ai-research-pack`: derived from `Maxey692`, `Maxey693`, `Maxey698`; AI planning, ML experimentation, reproducibility.
- `physics-research-pack`: derived from `Maxey694`â€“`Maxey697`; computational physics, quantum, HEP, physics data analysis.
- `music-production-pack`: derived from `Maxey700`â€“`Maxey705`; arrangement, drums, mix, mastering, vocal production, sound design.
- `droneos-pack`: derived from `Maxey712`â€“`Maxey716`; A2A messaging, localization, kinematics, scheduling, geofence and safety.

## Missing but required production packs

Add these even when they do not appear explicitly in the uploaded registries:

- `scw-runtime-pack`
- `memory-graph-ops-pack`
- `document-ingestion-pack`
- `web-research-citation-pack`
- `code-execution-build-pack`
- `security-privacy-pack`
- `schema-contracts-pack`
- `eval-benchmark-pack`
- `a2a-registry-pack`

## Mapping rule

For each incoming specialist or registry row:

1. determine the capability cluster
2. assign or create a pack
3. map the pack to the core role(s) it extends
4. define approved tools and validators
5. define memory ACL adjustments and output contracts
6. record incompatibilities and dependencies

## When to use `scripts/seed_pack_catalog.py`

Use the script when you receive a CSV registry of specialist agents and need a starter pack catalog. The script normalizes both uploaded registry shapes and groups rows into stable pack ids. Review the output manually and add the missing production packs if they do not appear in the source data.

