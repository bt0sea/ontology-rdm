import type { ReactNode } from "react";

import { EmptyState } from "../feedback/EmptyState";
import { Skeleton } from "../feedback/Skeleton";

export interface DataColumn<T> {
  key: string;
  header: string;
  width?: string;
  render: (row: T) => ReactNode;
}

interface DataTableProps<T> {
  ariaLabel: string;
  columns: DataColumn<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  emptyTitle: string;
  emptyDescription: string;
  loading?: boolean;
  rowActions?: (row: T) => ReactNode;
  offset?: number;
  limit?: number;
  total?: number;
  onPageChange?: (offset: number) => void;
}

export function DataTable<T>({
  ariaLabel,
  columns,
  rows,
  rowKey,
  emptyTitle,
  emptyDescription,
  loading = false,
  rowActions,
  offset = 0,
  limit = 50,
  total = rows.length,
  onPageChange,
}: DataTableProps<T>) {
  const columnCount = columns.length + (rowActions ? 1 : 0);
  const canPrevious = offset > 0;
  const canNext = offset + limit < total;

  return (
    <div className="data-table-frame">
      <div className="data-table-scroll">
        <table aria-label={ariaLabel}>
          <colgroup>
            {columns.map((column) => (
              <col key={column.key} style={{ width: column.width }} />
            ))}
            {rowActions ? <col className="action-column" /> : null}
          </colgroup>
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column.key} scope="col">
                  {column.header}
                </th>
              ))}
              {rowActions ? <th scope="col">操作</th> : null}
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={columnCount}>
                  <Skeleton lines={4} label={`${ariaLabel}正在加载`} />
                </td>
              </tr>
            ) : null}
            {!loading && rows.length === 0 ? (
              <tr>
                <td colSpan={columnCount}>
                  <EmptyState
                    title={emptyTitle}
                    description={emptyDescription}
                  />
                </td>
              </tr>
            ) : null}
            {!loading
              ? rows.map((row) => (
                  <tr key={rowKey(row)}>
                    {columns.map((column) => (
                      <td key={column.key}>{column.render(row)}</td>
                    ))}
                    {rowActions ? <td>{rowActions(row)}</td> : null}
                  </tr>
                ))
              : null}
          </tbody>
        </table>
      </div>
      {onPageChange && total > limit ? (
        <div className="table-pagination">
          <span>
            {offset + 1}-{Math.min(offset + limit, total)} / {total}
          </span>
          <div>
            <button
              type="button"
              disabled={!canPrevious}
              onClick={() => onPageChange(Math.max(0, offset - limit))}
            >
              上一页
            </button>
            <button
              type="button"
              disabled={!canNext}
              onClick={() => onPageChange(offset + limit)}
            >
              下一页
            </button>
          </div>
        </div>
      ) : null}
    </div>
  );
}
