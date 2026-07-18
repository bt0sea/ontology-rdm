import type {
  ObjectPropertyTerm,
  OntologyCatalog,
  OntologyClassTerm,
} from "../api/types";

function classTerm(
  catalog: OntologyCatalog,
  name: string,
): OntologyClassTerm | undefined {
  return catalog.classes.find((item) => item.name === name);
}

export function classMatches(
  catalog: OntologyCatalog,
  actualClass: string,
  expectedClass: string,
  seen: ReadonlySet<string> = new Set(),
): boolean {
  if (actualClass === expectedClass) {
    return true;
  }
  const key = `${actualClass}->${expectedClass}`;
  if (seen.has(key)) {
    return false;
  }
  const nextSeen = new Set(seen).add(key);
  const actual = classTerm(catalog, actualClass);
  if (
    actual?.parents.some((parent) =>
      classMatches(catalog, parent, expectedClass, nextSeen),
    )
  ) {
    return true;
  }
  const expected = classTerm(catalog, expectedClass);
  return Boolean(
    expected?.unionMembers.some((member) =>
      classMatches(catalog, actualClass, member, nextSeen),
    ),
  );
}

export function classesUnder(
  catalog: OntologyCatalog,
  topClass: string,
): OntologyClassTerm[] {
  return catalog.classes
    .filter(
      (item) =>
        item.topClass !== null && classMatches(catalog, item.name, topClass),
    )
    .sort((left, right) => left.name.localeCompare(right.name));
}

export function relationshipsFor(
  catalog: OntologyCatalog,
  subjectClass: string,
  targetClass?: string,
): ObjectPropertyTerm[] {
  return catalog.objectProperties
    .filter(
      (property) =>
        classMatches(catalog, subjectClass, property.domain) &&
        (!targetClass ||
          classMatches(catalog, targetClass, property.range)),
    )
    .sort((left, right) => left.name.localeCompare(right.name));
}
