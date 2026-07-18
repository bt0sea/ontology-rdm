import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Archive, Clock3, Edit3 } from "lucide-react";
import { useState } from "react";

import { archiveEntity, listEntities } from "../../api/entities";
import type { OntologyEntity } from "../../api/types";
import { DataTable } from "../../components/data/DataTable";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { ConfirmDialog } from "../../components/feedback/ConfirmDialog";
import { WorkLogDrawer } from "./WorkLogDrawer";

export function WorkLogsPage({ createInitially = false }: { createInitially?: boolean }) {
  const [drawerOpen, setDrawerOpen] = useState(createInitially);
  const [editing, setEditing] = useState<OntologyEntity | null>(null);
  const [archiving, setArchiving] = useState<OntologyEntity | null>(null);
  const queryClient = useQueryClient();
  const logs = useQuery({ queryKey: ["work-logs", 0, 50], queryFn: () => listEntities("work-logs", 0, 50) });
  const archive = useMutation({
    mutationFn: (item: OntologyEntity) => archiveEntity("work-logs", item.ontologyId),
    onSuccess: async () => {
      setArchiving(null);
      await queryClient.invalidateQueries({ queryKey: ["work-logs"] });
    },
  });
  return (
    <div>
      <header className="page-header">
        <div><span>WorkLog</span><h1>工时台账</h1></div>
        <button className="primary-command" type="button" onClick={() => setDrawerOpen(true)}><Clock3 size={17} />填报工时</button>
      </header>
      {logs.error ? <ApiErrorNotice error={logs.error} action="读取工时" /> : null}
      <DataTable
        ariaLabel="工时台账"
        columns={[
          { key: "name", header: "工作内容", render: (row) => <span><strong>{row.name}</strong><code>{row.ontologyId}</code></span> },
          { key: "date", header: "日期", render: (row) => <code>{String(row.workDate ?? "—")}</code> },
          { key: "hours", header: "工时", render: (row) => String(row.loggedHours ?? "—") },
        ]}
        rows={logs.data?.items ?? []}
        rowKey={(row) => row.ontologyId}
        loading={logs.isLoading}
        emptyTitle="暂无工时"
        emptyDescription="填报工时后将在这里显示。"
        rowActions={(row) => <div className="row-actions"><button type="button" title="编辑" aria-label={`编辑 ${row.name}`} onClick={() => setEditing(row)}><Edit3 size={16} /></button><button type="button" title="归档" aria-label={`归档 ${row.name}`} onClick={() => setArchiving(row)}><Archive size={16} /></button></div>}
      />
      <WorkLogDrawer open={drawerOpen || Boolean(editing)} entity={editing} onClose={() => { setDrawerOpen(false); setEditing(null); }} />
      <ConfirmDialog open={Boolean(archiving)} title="归档工时" description={`确认归档 ${archiving?.name ?? ""}？`} confirmLabel="归档" onCancel={() => setArchiving(null)} onConfirm={() => archiving && archive.mutate(archiving)} />
    </div>
  );
}
