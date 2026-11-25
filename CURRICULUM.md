# Curriculum

The learning path, built from the docs.temporal.io index as it stood on
2026-11-25. Paths in the "Sources" lines are relative to
`https://docs.temporal.io/`; append `.md` for raw Markdown. The index moves,
so re-read `llms.txt` and the section indexes when starting a new phase.

The order is provisional. The diagnostic in session 0 decides where to start
and what to skip, and later evidence can reorder it. Each unit is one or more
"learnings"; a learning is one idea taught and checked in one sitting.

Release stages noted below are what the docs showed on 2026-11-25 and must be
re-checked on the day the unit is taught.

## Strand that runs through every phase: Staff SA craft

Every unit ends with the customer side of the topic: when to recommend it,
when not to, what it costs, what objection it draws, and how to explain it to
an engineer and to an executive. Phase 13 collects the parts that do not
belong to a single feature.

## Phase 1: The execution model, precisely

The foundation everything else is diagnosed from.

- 1.1 Durable execution and what Temporal does and does not guarantee
- 1.2 Event History, Commands and Events; reading a history
- 1.3 Workflow Tasks, replay and determinism; what breaks replay
- 1.4 Tasks, Task Queues, polling and sticky execution
- 1.5 Workflow Id, Run Id, reuse and conflict policies, execution chains
- 1.6 Workflow Execution limits (history size and count, payload, pending
  operations) and why each exists

Sources: `durable-execution`, `encyclopedia/architecture/how-temporal-works`,
`encyclopedia/event-history`, `workflow-execution/event`, `workflow-definition`,
`tasks`, `task-queue`, `sticky-execution`, `workflow-execution/workflowid-runid`,
`workflow-execution/limits`, `references/events`, `references/commands`,
`references/workflow-task-errors`

## Phase 2: Activities and failure

- 2.1 The four Activity timeouts and what each detects
- 2.2 Retry Policies; where retries happen and who counts them
- 2.3 Heartbeats, cancellation delivery and long-running Activities
- 2.4 Failure types, application failures, non-retryable errors, Failure
  Converter
- 2.5 Workflow failure versus Workflow Task failure
- 2.6 Idempotency and the at-least-once contract
- 2.7 Local Activities: mechanics, costs, when they hurt
- 2.8 Activity operations: pause, unpause, reset, update options (parts in
  Public Preview)
- 2.9 Standalone Activities (Public Preview)
- 2.10 Cancellation versus termination; Workflow Pause (Pre-release)

Sources: `activities`, `activity-execution`, `encyclopedia/detecting-activity-failures`,
`encyclopedia/detecting-workflow-failures`, `encyclopedia/retry-policies`,
`encyclopedia/failures-and-error-handling`, `encyclopedia/application-failures`,
`references/failures`, `local-activity`, `activity-operations`,
`standalone-activity`, `encyclopedia/workflow/cancellation-and-termination`,
`encyclopedia/workflow/workflow-pause`, `best-practices/error-handling`

## Phase 3: Interaction and composition

- 3.1 Signals, Queries and Updates: mechanics and history footprint
- 3.2 Update validators, Update-with-Start, early return
- 3.3 Handler concurrency, draining handlers before completion
- 3.4 Timers, start delay, durable sleep
- 3.5 Child Workflows and Parent Close Policy; child versus Activity
- 3.6 Continue-As-New: when, how, what carries over
- 3.7 Schedules versus Cron; overlap and catch-up policies
- 3.8 Workflow Streams (Public Preview)
- 3.9 Nexus: endpoints, services, operations, registry, security, error
  handling; Standalone Nexus Operations (Public Preview)

Sources: `encyclopedia/workflow-message-passing`, `handling-messages`,
`sending-messages`, `workflow-streams`, `workflow-execution/timers-delays`,
`child-workflows`, `parent-close-policy`, `workflow-execution/continue-as-new`,
`schedule`, `cron-job`, `nexus` and its sub-pages, `standalone-nexus-operation`,
`cloud/nexus`

## Phase 4: Design patterns

- 4.1 Saga and distributed transactions
- 4.2 Entity Workflows, lifecycle, actor-style designs, locks and semaphores
- 4.3 Batch: iterator, sliding window, fan-out with children, MapReduce tree
- 4.4 External interaction: polling, approval, delayed callback,
  signal-with-start, request-response via Updates
- 4.5 Retry patterns: fast/slow, fixed count, fixed wall time, resumable
  Activity
- 4.6 Throughput and QoS: downstream rate limiting, Priority, Fairness
- 4.7 Latency: eager Workflow start, early return with Local Activities
- 4.8 Worker-specific Task Queues, execution affinity, specialised routing

Sources: `design-patterns` and its sub-pages, `guides` and its sub-pages,
`develop/task-queue-priority-fairness`, `task-routing`

## Phase 5: Workers and performance

- 5.1 Worker anatomy: pollers, slots, executors, the Workflow cache
- 5.2 Slot suppliers and resource-based tuning
- 5.3 The tuning metrics: schedule-to-start, slots available, poller counts
- 5.4 Task Queue internals: partitions, backlog, rate limits
- 5.5 Worker shutdown and graceful draining
- 5.6 Worker deployment topologies, autoscaling signals, alerting
- 5.7 Serverless Workers on Lambda, Cloud Run and AgentCore (Public Preview)

Sources: `workers`, `develop/worker-performance` and its sub-pages,
`develop/worker-tuning-reference`, `encyclopedia/workers/worker-shutdown`,
`best-practices/worker`, `best-practices/worker-alerting`,
`troubleshooting/worker-capacity`, `troubleshooting/performance-bottlenecks`,
`serverless-workers`, `production-deployment/worker-deployments`,
`references/sdk-metrics`

## Phase 6: Changing code safely

- 6.1 What makes a change non-deterministic
- 6.2 Patching: mechanics, lifecycle, cost
- 6.3 Worker Versioning: deployments, versions, pinned and auto-upgrade
  behaviour
- 6.4 Rollouts, ramping, recovering pinned Workflows after a bad rollout,
  sunset and garbage collection, upgrade on Continue-As-New
- 6.5 The Temporal Worker Controller on Kubernetes
- 6.6 Migrating from unversioned Workers
- 6.7 Replay testing and pre-production testing

Sources: `develop/safe-deployments`, `patching`, `worker-versioning`,
`production-deployment/worker-deployments/worker-versioning` and its sub-pages,
`production-deployment/worker-deployments/kubernetes-controller`,
`production-deployment/worker-deployments/recover-pinned-workflows`,
`production-deployment/worker-deployments/unversioned-to-versioned-migration`,
`best-practices/pre-production-testing`, `encyclopedia/worker-versioning-legacy`

## Phase 7: Data and security

- 7.1 The data conversion pipeline: Payload Converter, Codec, Failure
  Converter
- 7.2 Encryption, key management, Codec Server, remote data encoding
- 7.3 Large payloads: limits, claim check, External Storage (Public Preview)
- 7.4 Temporal Proxy (Public Preview)
- 7.5 Temporal Cloud security model: mTLS, API keys, service accounts
- 7.6 Access control: roles, custom roles, user groups, SAML, SCIM
- 7.7 Private connectivity: PrivateLink, Private Service Connect, connectivity
  rules
- 7.8 Context propagation, interceptors, plugins

Sources: `dataconversion` and the data conversion pages, `external-storage`,
`production-deployment/data-encryption`, `production-deployment/temporal-proxy`
and its sub-pages, `security`, `evaluate/cloud/security`,
`best-practices/security-controls`, `best-practices/cloud-access-control`,
`cloud/api-keys`, `cloud/certificates`, `cloud/manage-access` and its
sub-pages, `cloud/connectivity` and its sub-pages,
`encyclopedia/context-propagation`, `encyclopedia/interceptors`,
`encyclopedia/plugins`, `troubleshooting/blob-size-limit-error`

## Phase 8: Server internals

- 8.1 Frontend, History, Matching and Worker services
- 8.2 History shards, ownership, membership and the ring
- 8.3 Mutable state, the transfer, timer and visibility task queues
- 8.4 Persistence stores and their trade-offs
- 8.5 Visibility, Search Attributes, List Filters, dual visibility
- 8.6 Namespaces, Global Namespaces and replication
- 8.7 Archival

Sources: `encyclopedia/architecture/temporal-architecture`, `temporal-service`
and its sub-pages, `visibility`, `search-attribute`, `list-filter`,
`dual-visibility`, `namespaces`, `global-namespace`, and the
`temporalio/temporal` repository (architecture docs and source) for anything
the docs do not cover

## Phase 9: Temporal Cloud

- 9.1 Namespaces, Projects (Public Preview) and account structure
- 9.2 Actions, pricing and estimating a workload
- 9.3 Limits, APS and capacity modes
- 9.4 High Availability: replication, failover, connectivity, RPO and RTO
  (parts in Public Preview in selected regions)
- 9.5 SLOs, service health and what Cloud does and does not own
- 9.6 Cloud metrics with OpenMetrics; SDK metrics; Worker health
- 9.7 Audit logs, History Export, notifications
- 9.8 Automation: Cloud Ops API, tcld, Terraform provider
- 9.9 Migration: self-hosted to Cloud, between regions and providers
- 9.10 Cost optimisation and cost governance

Sources: `cloud` and its sub-pages, `evaluate/cloud` and its sub-pages,
`best-practices/managing-aps-limits`, `best-practices/managing-namespace`,
`best-practices/cost-optimization`, `best-practices/cost-governance`, `ops`,
`references/operation-list`, `guides/temporary-rate-limit-increases`

## Phase 10: Self-hosted operations

- 10.1 Deployment topologies and the production readiness checklist
- 10.2 Configuration and dynamic configuration
- 10.3 Monitoring the service; the metrics that matter
- 10.4 Upgrades and schema migration
- 10.5 Multi-Cluster Replication in practice
- 10.6 Self-hosted Nexus, Serverless Worker setup, embedded server
- 10.7 Cloud versus self-hosted: the honest comparison

Sources: `self-hosted-guide` and its sub-pages, `references/dynamic-configuration`,
`references/service-configuration`, `references/service-metrics`,
`production-deployment/self-hosted-guide/nexus`,
`evaluate/features/cloud-vs-self-hosted-features`

## Phase 11: Observability and troubleshooting

- 11.1 Reading SDK and service metrics together
- 11.2 Stuck Workflows, Workflow Task failures and non-determinism errors
- 11.3 Deadline exceeded, request failures, connection errors
- 11.4 Performance bottlenecks end to end
- 11.5 Missed Schedule Actions; Serverless Worker issues
- 11.6 Running an incident with a customer

Sources: `troubleshooting` and its sub-pages, `evaluate/features/observability`,
`references/sdk-metrics`, `references/workflow-task-errors`, `web-ui`,
`nexus/execution-debugging`

## Phase 12: AI and agents

- 12.1 Why durable execution fits agentic loops
- 12.2 Tool calling, human in the loop, guardrails, structured output
- 12.3 Agent framework integrations and durable MCP
- 12.4 Agent memory and state; agent gateway with Nexus
- 12.5 Positioning Temporal in an AI stack

Sources: `ai`, `ai/cookbook` and its sub-pages, `ai/featured/agent-gateway-nexus`,
`ai/featured/memory-state-stripe`, `integrations`, `with-ai`

## Phase 13: Staff SA craft

- 13.1 Use cases and qualification: where Temporal wins and where it should
  lose
- 13.2 Positioning against queues, state machines, schedulers and other
  durable execution products
- 13.3 Running an architecture review and a design partnership
- 13.4 Multi-tenant application patterns
- 13.5 Adoption at scale: platform teams, golden paths, namespace strategy
- 13.6 Sizing, cost modelling and the business case
- 13.7 Release stages, deprecation policy and setting customer expectations
- 13.8 Explaining Temporal at three altitudes: executive, architect, engineer

Sources: `evaluate/why-temporal`, `evaluate/understanding-temporal`,
`evaluate/use-cases-design-patterns`, `evaluate/features` and its sub-pages,
`evaluate/features/job-queue`, `best-practices/multi-tenant-patterns`,
`best-practices/knowledge-hub`, `evaluate/product-release-stages`,
`cloud/deprecation-policy`, plus the Temporal blog and case studies

## SDK depth

The learner's primary SDK is used for code in every phase. The per-SDK guides
(`develop/<language>/llms.txt`) are consulted as each unit needs them, with a
second SDK brought in where behaviour differs between languages.
