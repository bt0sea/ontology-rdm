import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { X } from "lucide-react";
import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import {
  createEntity,
  patchEntity,
  type EntityResource,
} from "../../api/entities";
import type { OntologyCatalog, OntologyEntity } from "../../api/types";
import { OntologySelect } from "../../components/ontology/OntologySelect";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import {
  ENTITY_FIELDS,
  entityIdentitySchema,
  toEntityPatch,
} from "./entity-schemas";

type FormValues = z.infer<typeof entityIdentitySchema> &
  Record<string, unknown>;

interface EntityDrawerProps {
  open: boolean;
  resource: EntityResource;
  topClass: string;
  title: string;
  catalog: OntologyCatalog;
  entity?: OntologyEntity | null;
  onClose: () => void;
}

function inputValue(value: unknown): string | number {
  if (Array.isArray(value)) {
    return value.join(", ");
  }
  if (typeof value === "string" || typeof value === "number") {
    return value;
  }
  return "";
}

function formDefaults(
  entity: OntologyEntity | null | undefined,
  topClass: string,
): FormValues {
  return {
    ontologyClass:
      typeof entity?.ontologyClass === "string"
        ? entity.ontologyClass
        : topClass,
    ontologyId: entity?.ontologyId ?? "",
    name: entity?.name ?? "",
    ...(entity ?? {}),
  };
}

export function EntityDrawer({
  open,
  resource,
  topClass,
  title,
  catalog,
  entity,
  onClose,
}: EntityDrawerProps) {
  const queryClient = useQueryClient();
  const editing = Boolean(entity);
  const {
    register,
    handleSubmit,
    reset,
    setValue,
    watch,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(entityIdentitySchema),
    defaultValues: formDefaults(entity, topClass),
  });
  useEffect(() => {
    reset(formDefaults(entity, topClass));
  }, [entity, reset, topClass, open]);

  const mutation = useMutation({
    mutationFn: async (values: FormValues) => {
      const normalized = Object.fromEntries(
        Object.entries(values).map(([key, value]) => [
          key,
          ENTITY_FIELDS[resource]?.find((field) => field.name === key)?.kind ===
          "tags"
            ? String(value ?? "")
                .split(",")
                .map((item) => item.trim())
                .filter(Boolean)
            : value,
        ]),
      );
      if (entity) {
        const patch = toEntityPatch(normalized, entity);
        return patchEntity(resource, entity.ontologyId, patch.properties);
      }
      return createEntity(resource, normalized);
    },
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: [resource] });
      onClose();
    },
  });

  if (!open) {
    return null;
  }

  return (
    <div className="drawer-backdrop">
      <aside className="entity-drawer" aria-label={editing ? `编辑${title}` : `新建${title}`}>
        <header>
          <div>
            <span>{topClass}</span>
            <h2>{editing ? `编辑${title}` : `新建${title}`}</h2>
          </div>
          <button type="button" onClick={onClose} aria-label="关闭" title="关闭">
            <X size={19} aria-hidden="true" />
          </button>
        </header>
        <form onSubmit={handleSubmit((values) => mutation.mutate(values))}>
          <OntologySelect
            label="本体 Class"
            catalog={catalog}
            topClass={topClass}
            value={String(watch("ontologyClass") ?? "")}
            onChange={(value) => setValue("ontologyClass", value)}
            disabled={editing}
            required
          />
          <label className="field-control">
            <span>本体 ID</span>
            <input {...register("ontologyId")} disabled={editing} />
            {errors.ontologyId ? <small>{String(errors.ontologyId.message)}</small> : null}
          </label>
          <label className="field-control">
            <span>名称</span>
            <input {...register("name")} />
            {errors.name ? <small>{String(errors.name.message)}</small> : null}
          </label>
          {ENTITY_FIELDS[resource]?.map((field) => (
            <label className="field-control" key={field.name}>
              <span>{field.label}</span>
              {field.kind === "textarea" ? (
                <textarea
                  rows={3}
                  defaultValue={String(entity?.[field.name] ?? "")}
                  {...register(field.name)}
                />
              ) : null}
              {field.kind === "select" ? (
                <select
                  defaultValue={String(entity?.[field.name] ?? "")}
                  {...register(field.name)}
                >
                  <option value="">请选择</option>
                  {field.options?.map((option) => (
                    <option key={option} value={option}>
                      {option}
                    </option>
                  ))}
                </select>
              ) : null}
              {!["textarea", "select"].includes(field.kind) ? (
                <input
                  type={
                    field.kind === "number"
                      ? "number"
                      : field.kind === "datetime-local"
                        ? "datetime-local"
                        : "text"
                  }
                  min={field.min}
                  max={field.max}
                  step={field.kind === "number" ? "any" : undefined}
                  defaultValue={inputValue(entity?.[field.name])}
                  {...register(field.name, {
                    valueAsNumber: field.kind === "number",
                  })}
                />
              ) : null}
            </label>
          ))}
          {mutation.error ? (
            <ApiErrorNotice error={mutation.error} action="保存" />
          ) : null}
          <footer>
            <button type="button" onClick={onClose}>
              取消
            </button>
            <button type="submit" className="primary-command" disabled={mutation.isPending}>
              保存更改
            </button>
          </footer>
        </form>
      </aside>
    </div>
  );
}
