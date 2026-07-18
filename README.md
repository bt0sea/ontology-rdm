# 本体驱动研发全生命周期管理系统

本项目是可直接运行的参考实现。`ontology/domain.ttl` 是唯一业务语义规范；Pydantic 模型、Neo4j 标签/关系、提交校验、统计路径和 SWRL 映射均在启动时与本体注册表核对。

## 架构边界

- Neo4j 保存人员、项目、任务、缺陷、产出、资源、里程碑及其本体关系，是业务语义事实源。
- MySQL 仅保存幂等请求、Git/Jira 事件状态与审计错误，不参与业务统计。
- 所有追溯、负荷、效能、进度和风险统计只执行 Neo4j 图查询。
- 聚合、闭世界否定和动态时间不属于标准 SWRL 的原生能力，因此 Turtle 使用合法 `swrl:Imp` 表达语义，Python `RuleCatalog` 使用受控映射键执行参数化 Cypher。

## 启动

要求 Docker Engine 与 Docker Compose v2：

```bash
docker compose up --build -d
docker compose ps
```

服务地址：

- 研发管理前端：<http://127.0.0.1:8000/>
- API：<http://127.0.0.1:8000/v1>
- Swagger：<http://127.0.0.1:8000/docs>
- Neo4j Browser：<http://127.0.0.1:7474>

启动入口会先执行 Alembic 迁移，再解析 Turtle、创建 Neo4j 唯一约束/索引和导入 OWL/SWRL 元数据，最后启动 API。初始化操作使用 `IF NOT EXISTS`/`MERGE`，可重复执行。

停止服务但保留数据：

```bash
docker compose down
```

删除本地参考数据：

```bash
docker compose down -v
```

## 本体内容

七大顶级类为 `ResearchPersonnel`、`Project`、`DevelopmentTask`、`Defect`、`DevelopmentArtifact`、`DevelopmentResource` 和 `Milestone`。本体定义完整子类、双向对象关系、数据属性、唯一/互斥/数值/基数公理，以及 RDM-R001 至 RDM-R010 十条推理规则。

修改规则阈值时只编辑 `ontology/domain.ttl` 中相应规则的 `rdm:thresholdValue`、`rdm:secondaryThreshold`、`rdm:tertiaryThreshold` 或 `rdm:windowDays`，重启 API 后生效。不要在路由或领域服务中增加规则条件。

## 核心接口

- CRUD：`/v1/personnel`、`/v1/projects`、`/v1/tasks`、`/v1/artifacts`、`/v1/work-logs`
- 推理：`POST /v1/inference/run`、`GET /v1/inference/warnings`
- 统计：`/v1/analytics/personnel/{id}/workload|trace|efficiency`
- 项目与风险：`/v1/analytics/projects/{id}/progress`、`/v1/analytics/tasks/risks`
- 集成：`POST /v1/integrations/git/events`、`POST /v1/integrations/jira/events`
- 本体：`GET /v1/ontology/metadata`、`POST /v1/ontology/validate`

所有业务写请求必须携带 `Idempotency-Key`，Git/Jira 事件使用 payload 中的 `event_id`。完整请求可直接在 [examples/requests.http](examples/requests.http) 中执行。

## 文件上传

`POST /v1/artifacts/upload` 使用 multipart：

- `metadata`：具体 `DevelopmentArtifact` 子类的 JSON。
- `file`：二进制文件。
- `personId`、`taskId`、`projectId`：已有本体实例 ID。

服务流式计算 SHA-256、大小和媒体类型，默认最大 50 MiB。文件写入 `upload_data` 卷，Neo4j 只保存哈希、大小、媒体类型与受控路径。

## Git/Jira 事件

首版提供离线标准适配器，不连接真实账号。示例 payload 位于 `tests/fixtures/`。Git 支持 `push` 与 `merge_request`，Jira 支持 Story、Epic、Task、Sub-task、Test 和 Bug。未知类型返回 422，不会创造本体外 Class。

Git payload 引用 Jira `task_id` 时，对应 Jira issue 必须已同步，以便创建 `hasArtifact` 关系。推荐同步顺序为 Jira issue 事件在前，Git 产出事件在后。

## 本地测试

使用 Python 3.12：

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m pytest -q
```

真实栈验收：

```bash
docker compose up --build -d
TEST_API_URL=http://127.0.0.1:8000 .venv/bin/python -m pytest tests/acceptance/test_lifecycle.py -q
```

静态检查：

```bash
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy app
```

## 前端开发

生产镜像会先构建 `frontend/`，再由 FastAPI 同源托管，不增加 Compose 服务。前端提供管理者与研发人员两种运行视角；角色状态仅保存在浏览器本地，不创建认证或权限实体。切换到研发人员后，必须从后端已有 `ResearchPersonnel` 实例中选择当前人员。

本地热更新：

```bash
cd frontend
npm install
npm run dev
```

Vite 默认运行在 <http://127.0.0.1:5173>，并将 `/v1`、`/health` 和 `/openapi.json` 代理到 8000 端口的 FastAPI。

前端门禁：

```bash
cd frontend
npm test
npm run typecheck
npm run build
npx playwright install chromium
TEST_BASE_URL=http://127.0.0.1:8000 npm run e2e
```

前端不会计算 SWRL 结果、负荷、完成率、风险或效能。Class、ObjectProperty、DataProperty 和规则选择来自 `GET /v1/ontology/metadata`；所有统计与追溯数据来自后端图查询。

## 错误响应

统一错误体包含 `code`、`message`、`ontologyTerm`、`axiomOrRuleId` 和 `details`。类型/枚举问题返回 422，公理或幂等冲突返回 409，实体不存在返回 404，存储不可用返回 503。
