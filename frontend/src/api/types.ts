export interface PageResponse<T> {
  items: T[];
  total: number;
  offset: number;
  limit: number;
}

export interface OntologyEntity {
  ontologyClass: string;
  ontologyId: string;
  name: string;
  description?: string | null;
  lifecycleStatus?: string;
  createdAt?: string;
  updatedAt?: string;
  externalId?: string | null;
  [property: string]: unknown;
}

export interface OntologyClassTerm {
  name: string;
  iri: string;
  parents: string[];
  topClass: string | null;
  label: string | null;
  unionMembers: string[];
}

export interface ObjectPropertyTerm {
  name: string;
  iri: string;
  domain: string;
  range: string;
  inverse: string;
  functional: boolean;
  irreflexive: boolean;
}

export interface DataPropertyTerm {
  name: string;
  iri: string;
  domain: string;
  range: string;
  pythonType: string;
  functional: boolean;
  minimum: number | null;
  maximum: number | null;
}

export interface OntologyRuleTerm {
  ruleId: string;
  iri: string;
  mappingKey: string;
  enabled: boolean;
  severity: string;
  threshold: number;
  secondaryThreshold: number | null;
  tertiaryThreshold: number | null;
  windowDays: number;
}

export interface OntologyCatalog {
  namespace: string;
  topLevelClasses: string[];
  topLevelClassCount: number;
  businessClassCount: number;
  dataPropertyCount: number;
  objectPropertyCount: number;
  ruleCount: number;
  enabledRuleCount: number;
  classes: OntologyClassTerm[];
  objectProperties: ObjectPropertyTerm[];
  dataProperties: DataPropertyTerm[];
  rules: OntologyRuleTerm[];
}

export interface DomainErrorBody {
  code?: string;
  message?: string;
  ontologyTerm?: string | null;
  axiomOrRuleId?: string | null;
  details?: unknown;
}

export interface InferenceRequest {
  ruleIds: string[];
  scopeClass?: string | null;
  scopeIds: string[];
  asOf?: string | null;
  persist: boolean;
}

export interface InferenceResult {
  ruleId: string;
  mappingKey: string;
  subjectId: string;
  resultClass: string;
  severity: string;
  evidenceIds: string[];
  evaluationWindow?: string | null;
  value?: number | null;
  persistedId?: string | null;
}

export interface MetricResult {
  metricName: string;
  metricValue: number;
  ontologyClass?: string;
  ontologyId?: string;
  [property: string]: unknown;
}
