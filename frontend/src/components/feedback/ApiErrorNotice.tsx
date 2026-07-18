import { AlertTriangle } from "lucide-react";

import { ApiError } from "../../api/client";

interface ApiErrorNoticeProps {
  error: unknown;
  action?: string;
  onRetry?: () => void;
}

export function ApiErrorNotice({
  error,
  action = "请求",
  onRetry,
}: ApiErrorNoticeProps) {
  const apiError = error instanceof ApiError ? error : null;
  const message = apiError?.message ?? "服务暂时不可用，请检查连接后重试。";

  return (
    <div className="error-notice" role="alert">
      <AlertTriangle size={19} aria-hidden="true" />
      <div>
        <strong>{action}未完成</strong>
        <p>{message}</p>
        {apiError?.ontologyTerm ? <code>{apiError.ontologyTerm}</code> : null}
        {apiError?.axiomOrRuleId ? <code>{apiError.axiomOrRuleId}</code> : null}
      </div>
      {onRetry ? (
        <button type="button" onClick={onRetry}>
          重试
        </button>
      ) : null}
    </div>
  );
}
