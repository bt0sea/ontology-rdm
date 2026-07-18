import type { OntologyCatalog } from "../../api/types";
import { classesUnder, relationshipsFor } from "../../ontology/catalog";

interface OntologySelectProps {
  label: string;
  catalog: OntologyCatalog;
  value: string;
  onChange: (value: string) => void;
  topClass?: string;
  subjectClass?: string;
  targetClass?: string;
  disabled?: boolean;
  required?: boolean;
}

export function OntologySelect({
  label,
  catalog,
  value,
  onChange,
  topClass,
  subjectClass,
  targetClass,
  disabled,
  required,
}: OntologySelectProps) {
  const options = subjectClass
    ? relationshipsFor(catalog, subjectClass, targetClass).map((item) => ({
        value: item.name,
        label: item.name,
      }))
    : classesUnder(catalog, topClass ?? "").map((item) => ({
        value: item.name,
        label: item.label ?? item.name,
      }));

  return (
    <label className="field-control">
      <span>{label}</span>
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled}
        required={required}
      >
        <option value="">请选择</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
