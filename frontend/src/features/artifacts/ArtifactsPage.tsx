import { Upload } from "lucide-react";
import { useState } from "react";

import { useRole } from "../../app/role-context";
import { EntityListPage } from "../entities/EntityListPage";
import { ArtifactUploadDrawer } from "./ArtifactUploadDrawer";

export function ArtifactsPage() {
  const { role } = useRole();
  const [uploadOpen, setUploadOpen] = useState(false);
  return (
    <div>
      <div className="feature-command-bar">
        <button className="primary-command" type="button" onClick={() => setUploadOpen(true)}>
          <Upload size={17} aria-hidden="true" />上传产出
        </button>
      </div>
      <EntityListPage
        title="研发产出"
        singular="产出"
        resource="artifacts"
        topClass="DevelopmentArtifact"
        detailBase="/artifacts"
        allowWrite={role.mode === "manager"}
      />
      <ArtifactUploadDrawer open={uploadOpen} onClose={() => setUploadOpen(false)} />
    </div>
  );
}
