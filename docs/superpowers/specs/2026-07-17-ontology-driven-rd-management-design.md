# 本体驱动研发全生命周期管理系统设计

日期：2026-07-17

## 1. 目标与边界

本项目从零构建一个可直接运行的参考系统。系统以 OWL/Turtle 研发管理领域本体为唯一业务语义规范，所有业务实体、关系、字段、校验、图查询、统计和推理必须能回溯到本体定义。

首版交付包括：FastAPI API、Neo4j 语义事实图库、MySQL 操作台账、Pydantic 类型模型、本体初始化、完整核心 CRUD、工时和文件产出、可配置规则推理、统计追溯、Git/Jira 事件适配、Docker Compose、接口示例和自动化测试。

首版不包含生产级 OAuth2/RBAC、分布式事务协调、对象存储、真实 Git/Jira 账号连接和通用 SWRL/JVM 推理器。这些能力保留清晰扩展点，但不影响参考系统的完整运行与验收。

## 2. 已确认决策

1. 采用“本体注册表 + 显式 Pydantic 类型模型”架构。
2. Neo4j 是业务语义事实源；MySQL 只记录幂等请求、同步事件、状态和审计结果。
3. Git/Jira 首版提供标准 Webhook/导入适配器，不依赖真实外部账号。
4. 推理执行受控 SWRL 子集：Turtle 保留标准 `swrl:Imp`，Python 映射器处理聚合、闭世界否定和时间窗口。
5. 统计、追溯、负荷和风险接口只查询 Neo4j 本体实例图，不使用 MySQL 业务统计。
6. 有关联实体使用归档语义；只有无关联误录数据允许物理删除。

## 3. 总体架构

系统分为五层：

1. OWL 规范层：`ontology/domain.ttl` 定义类、属性、公理和 SWRL 规则。
2. 本体运行时层：解析并构建只读 `OntologyRegistry`、`OntologyValidator` 和 `RuleCatalog`。
3. 领域服务层：实现人员、项目、任务、产出、工时、推理、统计、追溯与同步用例。
4. 存储适配层：Neo4j 本体图仓储和 MySQL 操作台账仓储。
5. 接口层：FastAPI 路由、显式 Pydantic 模型和统一错误响应。

启动时，应用必须验证显式模型与本体注册表的一致性。任何模型字段、实体类型、关系、状态或规则映射无法在本体中解析时，应用拒绝启动。

## 4. 本体设计

### 4.1 命名

本体使用稳定英文 IRI，例如 `rdm:DevelopmentTask` 和 `rdm:primaryAssignedTo`，并为所有公开术语提供中文 `rdfs:label` 与 `rdfs:comment`。

### 4.2 七大顶级类

- `ResearchPersonnel`
  - `Developer`
  - `TestEngineer`
  - `Architect`
  - `DevOpsEngineer`
  - `TechnicalManager`
- `Project`
  - `ProductProject`
  - `PlatformProject`
  - `MaintenanceProject`
- `DevelopmentTask`
  - `RequirementTask`
  - `DesignTask`
  - `CodingTask`
  - `TestingTask`
  - `ReviewTask`
  - `DefectFixTask`
- `Defect`
  - `FunctionalDefect`
  - `PerformanceDefect`
  - `SecurityDefect`
  - `CompatibilityDefect`
- `DevelopmentArtifact`
  - `CodeCommit`
  - `MergeRequest`
  - `ReviewRecord`
  - `TestReport`
  - `BuildArtifact`
  - `TechnicalDocument`
  - `ReleasePackage`
  - `WorkLog`
  - `WorkloadWarning`
  - `TaskRiskAssessment`
  - `QualityAssessment`
  - `EfficiencyMetric`
- `DevelopmentResource`
  - `SourceRepository`
  - `DevelopmentEnvironment`
  - `TestEnvironment`
  - `TechnologyStack`
  - `ComputeResource`
  - `DevelopmentTool`
- `Milestone`
  - `SprintMilestone`
  - `ReleaseMilestone`
  - `DeliveryMilestone`

七大顶级类通过 `owl:AllDisjointClasses` 声明两两互斥。工时记录、预警、风险和效能指标作为分析或记录型研发产出建模，不增加第八个业务顶级类。

### 4.3 对象关系

核心关系包括：

- `belongsToProject` / `hasProjectItem`
- `memberOfProject` / `hasProjectMember`
- `assignedTo` / `worksOnTask`
- `primaryAssignedTo` / `primaryResponsibleFor`
- `reviews` / `reviewedBy`
- `produces` / `createdBy`
- `dependsOn` / `isDependencyOf`
- `blocks` / `blockedBy`
- `requiresResource` / `requiredByTask`
- `targetsMilestone` / `hasMilestoneTask`
- `reportsDefect` / `reportedBy`
- `affectsTask` / `hasDefect`
- `fixedByTask` / `fixesDefect`
- `evidencedByArtifact` / `isEvidenceFor`
- `recordsWorkFor` / `hasWorkLog`

所有关系声明 domain、range；可逆关系声明 `owl:inverseOf`。任务依赖和阻塞关系为非自反关系。Neo4j 只能创建注册表中存在的关系类型。

### 4.4 数据属性

通用属性包括 `ontologyId`、`name`、`description`、`createdAt`、`updatedAt`、`lifecycleStatus` 和 `externalId`。

领域属性覆盖：

- 人员：邮箱、技术栈、职级、周工时容量。
- 项目：项目状态、计划与实际起止时间、完成率。
- 任务：状态、优先级、计划与实际工时、完成率、计划与实际起止时间。
- 缺陷：严重度、状态、发现时间、修复时间。
- 产出：产出类型、文件哈希、媒体类型、文件大小、存储路径、代码行数、覆盖率、发生时间。
- 资源：资源类型、可用状态、容量、地址。
- 里程碑：状态、目标日期、完成率。
- 推理产出：规则标识、严重级别、评估窗口、指标名称、指标值、证据标识集合。

### 4.5 公理与约束

- `ontologyId` 使用 `owl:hasKey`，并在 Neo4j 创建唯一约束。
- 当前状态数据属性为函数属性，状态、优先级和严重度使用枚举数据范围。
- 工时必须非负；单次工时不超过 24 小时。
- 完成率和覆盖率范围为 0 到 100。
- 每个任务最多一名主负责人。
- 人员不能同时承担多个活动主任务。
- 完成任务必须有实际完成时间和至少一个研发产出。
- 结束时间不得早于开始时间。
- 跨实例、聚合和闭世界约束由公理映射校验器执行。

## 5. Pydantic 模型设计

模型采用继承结构：`OntologyEntity` 定义通用字段，七大顶级类模型继承该基类，所有具体子类再继承对应顶级类。API 使用带 `ontology_class` 判别字段的显式联合类型，OpenAPI 能展示具体请求和响应结构。

模型本身负责数据类型与局部范围校验；`OntologyValidator` 负责本体术语、domain/range、唯一性、跨实例和聚合约束。关系请求使用受控枚举并再次通过注册表解析，不允许任意字符串成为图关系。

## 6. 存储设计

### 6.1 Neo4j

业务节点同时携带 `OntologyEntity`、顶级类和具体类标签。节点属性使用本体数据属性的本地名；关系类型由对象属性映射得到。

初始化脚本解析 Turtle，创建唯一约束和索引，并导入 OWL Class、Property、Restriction 与 SWRL Rule 元数据。实例图库只使用领域本体关系和标准 RDF/OWL 元关系。

所有 Cypher 通过白名单查询构造器生成。动态标签、关系和属性必须先由 `OntologyRegistry` 解析；路由和服务不得拼接任意图术语。

### 6.2 MySQL

MySQL 仅保存以下操作台账：

- 幂等请求键、请求类型、请求状态和时间戳。
- Git/Jira 外部事件标识、来源、payload 哈希和处理结果。
- 写操作审计结果和错误信息。

MySQL 不保存用于人员、任务、产出、风险或效能统计的业务副本。

### 6.3 写入流程

1. Pydantic 校验类型和局部范围。
2. 注册表验证 Class、属性、关系、domain/range 和枚举。
3. 校验器查询 Neo4j 并执行跨实例公理。
4. MySQL 以幂等键登记 `pending`。
5. Neo4j 单事务写入实体和关系。
6. MySQL 标记 `succeeded` 或 `failed`。
7. 按请求配置触发相关规则推理。

若进程在图事务完成后中断，重复请求通过确定性实体 ID 与幂等台账恢复，不创建重复业务实例。

## 7. SWRL 推理设计

标准 SWRL 不支持通用聚合、闭世界否定和动态当前时间。每条规则因此采用双层表示：

1. 合法 `swrl:Imp` 描述类、属性和语义结论。
2. Annotation Property 描述 `mappingKey`、启用状态、阈值、窗口和严重级别。

`RuleCatalog` 启动时验证启用规则与 Python 映射器一一对应。映射器将受控扩展编译为参数化 Cypher；Turtle 中不保存任意 Python 或 Cypher。

规则清单：

| ID | 规则 | 结果 |
|---|---|---|
| RDM-R001 | 周工时超过阈值 | `WorkloadWarning` |
| RDM-R002 | 多个活动主任务 | `WorkloadWarning` |
| RDM-R003 | 截止时间已过且未完成 | `TaskRiskAssessment` |
| RDM-R004 | 存在未解除阻塞关系 | `TaskRiskAssessment` |
| RDM-R005 | 活动任务缺少必需可用资源 | `TaskRiskAssessment` |
| RDM-R006 | 代码覆盖率低于阈值 | `QualityAssessment` |
| RDM-R007 | 每千行代码缺陷数超过阈值 | `QualityAssessment` |
| RDM-R008 | 临近里程碑且未完成任务比例过高 | `TaskRiskAssessment` |
| RDM-R009 | 代码产出缺少评审记录 | `QualityAssessment` |
| RDM-R010 | 按时、工时未超估、覆盖率达标且无严重缺陷 | `EfficiencyMetric` |

推理请求可指定人员、项目、任务或全局范围，以及 `as_of` 时间。结果使用 `ruleId + subjectId + evaluationWindow` 生成确定性键。`persist=false` 只返回结果；`persist=true` 将分析产出及证据关系写回图。

## 8. API 设计

核心 CRUD：

- `/v1/personnel`
- `/v1/projects`
- `/v1/tasks`
- `/v1/artifacts`
- `/v1/work-logs`

每类资源支持创建、按 ID 查询、分页列表、局部更新和删除/归档。任务提供负责人、评审人、依赖、阻塞、资源和里程碑关系管理接口。

推理、统计与集成：

- `POST /v1/inference/run`
- `GET /v1/inference/warnings`
- `GET /v1/analytics/personnel/{id}/workload`
- `GET /v1/analytics/personnel/{id}/trace`
- `GET /v1/analytics/personnel/{id}/efficiency`
- `GET /v1/analytics/projects/{id}/progress`
- `GET /v1/analytics/tasks/risks`
- `POST /v1/integrations/git/events`
- `POST /v1/integrations/jira/events`
- `GET /v1/ontology/metadata`
- `POST /v1/ontology/validate`

产出上传使用 multipart 请求，将文件写入受控本地卷，在图中保存 SHA-256、大小、媒体类型和路径。

## 9. 错误处理

统一错误体包含 `code`、`message`、`ontology_term`、`axiom_or_rule_id` 和 `details`。

- 422：Pydantic 类型、枚举或局部范围错误。
- 409：唯一性、状态互斥、主任务、累计工时等公理冲突。
- 404：实体或关系端点不存在。
- 503：Neo4j 或 MySQL 不可用。

公理校验失败时不写图。推理命中通常保留业务事实，并生成预警、风险或效能产出。

## 10. Git/Jira 适配

Git 适配器接收 push、commit 和 merge request/pull request 标准化 payload，映射为 `CodeCommit`、`MergeRequest`、`ReviewRecord`、人员、任务和项目之间的本体关系。

Jira 适配器接收 issue create/update/transition payload，根据 issue 类型映射为已有的任务或缺陷子类。外部项目、人员和 issue 标识通过本体中的 `externalId` 关联。

每个事件以来源、外部事件 ID 和 payload 哈希生成幂等键。适配器不得创建本体中不存在的类、属性或关系。

## 11. 运行与部署

Docker Compose 启动 FastAPI、Neo4j 和 MySQL，并挂载上传文件卷。启动流程依次执行 MySQL 迁移、Turtle 解析、本体一致性检查、Neo4j 约束与索引初始化、本体元数据导入，最后启动 API。

Swagger 位于 `/docs`。README 提供环境变量、启动命令、初始化、接口示例、测试命令和常见故障排查。

## 12. 测试策略

1. 本体测试：Turtle 可解析、七大顶级类齐全且互斥、属性 domain/range 完整、数值限制存在、十条 SWRL 规则有效。
2. 映射测试：所有本体 Class 都有 Pydantic 模型；所有公开模型字段和关系都能反查本体定义。
3. 单元测试：公理校验、规则映射、Git/Jira 转换、幂等键和错误模型。
4. API 测试：完整 CRUD、文件上传、工时填报、非法提交拦截、推理和统计响应。
5. 集成测试：真实 Neo4j/MySQL 容器中验证事务、关系、图聚合、十条规则和重复外部事件。

## 13. 验收标准

1. 同一人员已有活动主任务时，再分配第二个主任务返回 409。
2. 单次工时超过 24 小时或单日累计超过 24 小时被拦截。
3. 超期、阻塞、缺资源和低覆盖率测试数据产生对应规则及证据。
4. 人员追溯包含项目、任务、提交、缺陷、评审和工时链路。
5. 效能统计只来自 Neo4j 产出关系，不读取 MySQL 业务数据。
6. 重复 Git/Jira 事件不创建重复实例。
7. 修改 Turtle 中规则阈值并重启后，推理行为改变，无需修改路由或领域服务。
8. Docker Compose 可启动完整系统，自动化测试和示例请求可复现上述场景。

## 14. 交付物

- 完整 `ontology/domain.ttl`。
- FastAPI、Pydantic、Neo4j 与 MySQL 源码。
- 本体和数据库初始化脚本。
- Docker Compose 与环境变量示例。
- Git/Jira 标准事件示例和适配器。
- 接口调用示例、推理测试数据和自动化测试。
- README 与架构说明。
