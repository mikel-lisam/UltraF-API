import { useEffect, useState } from 'react';
import { getSchema } from '../features/schemas/schema-api';
import type { SchemaDocument } from '../features/schemas/schema-types';
import { JsonViewer } from '../components/common/JsonViewer';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';

export function SchemasPage() {
  const [schema, setSchema] = useState<SchemaDocument | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSchema()
      .then(setSchema)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <header className="page-header">
        <h1>Schemas</h1>
        <p>OpenAPI document generated from your application.</p>
      </header>
      {error ? (
        <ErrorState error={error} />
      ) : loading ? (
        <LoadingState />
      ) : schema ? (
        <div className="panel">
          <div className="panel-header">
            <h2>{schema.info?.title ?? 'OpenAPI'} · {schema.info?.version ?? ''}</h2>
          </div>
          <div className="panel-body">
            <JsonViewer value={schema} />
          </div>
        </div>
      ) : null}
    </div>
  );
}
