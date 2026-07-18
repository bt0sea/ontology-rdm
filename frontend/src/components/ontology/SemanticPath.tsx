export interface SemanticNode {
  ontologyId: string;
  ontologyClass: string;
  label: string;
}

interface SemanticPathProps {
  nodes: SemanticNode[];
  relationships: string[];
  ariaLabel?: string;
}

export function SemanticPath({
  nodes,
  relationships,
  ariaLabel = "本体语义路径",
}: SemanticPathProps) {
  return (
    <div className="semantic-path" aria-label={ariaLabel}>
      {nodes.map((node, index) => (
        <div className="semantic-segment" key={`${node.ontologyId}-${index}`}>
          <div className="semantic-node">
            <span>{node.ontologyClass}</span>
            <strong>{node.label}</strong>
            <code>{node.ontologyId}</code>
          </div>
          {relationships[index] ? (
            <div className="semantic-relation">
              <span>{relationships[index]}</span>
              <i aria-hidden="true" />
            </div>
          ) : null}
        </div>
      ))}
    </div>
  );
}
