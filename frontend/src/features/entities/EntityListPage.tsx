import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Archive, Edit3, Plus, RefreshCw } from "lucide-react";
import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import {
  archiveEntity,
  listEntities,
  type EntityResource,
} from "../../api/entities";
import { getOntologyCatalog } from "../../api/ontology";
import type { OntologyEntity } from "../../api/types";
import { DataTable } from "../../components/data/DataTable";
import { StatusBadge } from "../../components/data/StatusBadge";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { ConfirmDialog } from "../../components/feedback/ConfirmDialog";
import { EntityDrawer } from "./EntityDrawer";

interface EntityListPageProps {
  title: string;
  singular: string;
  resource: EntityResource;
  topClass: string;
  detailBase: string;
  allowWrite: boolean;
}

export function EntityListPage({
  title,
  singular,
  resource,
  topClass,
  detailBase,
  allowWrite,
}: EntityListPageProps) {
  const [offset, setOffset] = useState(0);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [editing, setEditing] = useState<OntologyEntity | null>(null);
  const [archiving, setArchiving] = useState<OntologyEntity | null>(null);
  const [searchParams, setSearchParams] = useSearchParams();
  const createOpen = searchParams.get("create") === "1";
  const queryClient = useQueryClient();
  const entities = useQuery({
    queryKey: [resource, offset, 50],
    queryFn: () => listEntities(resource, offset, 50),
  });
  const catalog = useQuery({
    queryKey: ["ontology", "catalog"],
    queryFn: getOntologyCatalog,
  });
  const archive = useMutation({
    mutationFn: (entity: OntologyEntity) =>
      archiveEntity(resource, entity.ontologyId),
    onSuccess: async () => {
      setArchiving(null);
      await queryClient.invalidateQueries({ queryKey: [resource] });
    },
  });
  const rows = useMemo(
    () =>
      (entities.data?.items ?? []).filter((entity) => {
        const textMatch =
          !search ||
          entity.name.toLowerCase().includes(search.toLowerCase()) ||
          entity.ontologyId.toLowerCase().includes(search.toLowerCase());
        const entityStatus = String(
          entity.taskStatus ??
            entity.projectStatus ??
            entity.personnelStatus ??
            entity.lifecycleStatus ??
            "",
        );
        return textMatch && (!status || entityStatus === status);
      }),
    [entities.data, search, status],
  );

  return (
    <div className="entity-page">
      <header className="page-header">
        <div>
          <span>{topClass}</span>
          <h1>{title}</h1>
        </div>
        {allowWrite ? (
          <button
            className="primary-command"
            type="button"
            onClick={() => setSearchParams({ create: "1" })}
          >
            <Plus size={17} aria-hidden="true" />
            新建{singular}
          </button>
        ) : null}
      </header>
      <div className="list-toolbar">
        <label>
          <span>当前页筛选</span>
          <input
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="名称或本体 ID"
          />
        </label>
        <label>
          <span>状态</span>
          <select value={status} onChange={(event) => setStatus(event.target.value)}>
            <option value="">全部</option>
            {[
              "Available",
              "Busy",
              "Planned",
              "Active",
              "InProgress",
              "Blocked",
              "Completed",
              "Cancelled",
            ].map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
        </label>
        <button
          type="button"
          aria-label="刷新"
          title="刷新"
          onClick={() => entities.refetch()}
        >
          <RefreshCw size={17} aria-hidden="true" />
        </button>
      </div>
      {entities.error ? <ApiErrorNotice error={entities.error} action="读取列表" onRetry={() => entities.refetch()} /> : null}
      <DataTable
        ariaLabel={title}
        columns={[
          {
            key: "name",
            header: "名称",
            width: "34%",
            render: (row) => (
              <Link className="entity-link" to={`${detailBase}/${encodeURIComponent(row.ontologyId)}`}>
                <strong>{row.name}</strong>
                <code>{row.ontologyId}</code>
              </Link>
            ),
          },
          {
            key: "class",
            header: "本体 Class",
            width: "22%",
            render: (row) => <code>{String(row.ontologyClass ?? topClass)}</code>,
          },
          {
            key: "status",
            header: "状态",
            render: (row) => {
              const value = String(
                row.taskStatus ??
                  row.projectStatus ??
                  row.personnelStatus ??
                  row.lifecycleStatus ??
                  "Active",
              );
              return <StatusBadge value={value} tone={value === "Blocked" ? "risk" : "default"} />;
            },
          },
        ]}
        rows={rows}
        rowKey={(row) => row.ontologyId}
        loading={entities.isLoading}
        emptyTitle={`暂无${title}`}
        emptyDescription={`创建${singular}后将在这里显示。`}
        offset={offset}
        limit={entities.data?.limit ?? 50}
        total={entities.data?.total ?? 0}
        onPageChange={setOffset}
        rowActions={
          allowWrite
            ? (row) => (
                <div className="row-actions">
                  <button type="button" aria-label={`编辑 ${row.name}`} title="编辑" onClick={() => setEditing(row)}>
                    <Edit3 size={16} aria-hidden="true" />
                  </button>
                  <button type="button" aria-label={`归档 ${row.name}`} title="归档" onClick={() => setArchiving(row)}>
                    <Archive size={16} aria-hidden="true" />
                  </button>
                </div>
              )
            : undefined
        }
      />
      {catalog.data ? (
        <EntityDrawer
          open={createOpen || Boolean(editing)}
          resource={resource}
          topClass={topClass}
          title={singular}
          catalog={catalog.data}
          entity={editing}
          onClose={() => {
            setEditing(null);
            setSearchParams({});
          }}
        />
      ) : null}
      <ConfirmDialog
        open={Boolean(archiving)}
        title={`归档${singular}`}
        description={`确认归档 ${archiving?.name ?? ""}？图谱事实将按后台规则处理。`}
        confirmLabel="归档"
        busy={archive.isPending}
        onCancel={() => setArchiving(null)}
        onConfirm={() => archiving && archive.mutate(archiving)}
      />
    </div>
  );
}
