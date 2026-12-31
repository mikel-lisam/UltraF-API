import type { TestCase } from '../../types/testing';
import { RequestEditor } from '../request/RequestEditor';
import { TestInspector } from './TestInspector';
import { TestRunner } from './TestRunner';
import { TestResults } from './TestResults';
import type { TestRunResult } from '../../types/testing';

export interface TestBuilderProps { test: TestCase; onChange: (test: TestCase) => void; onRun?: () => void; running?: boolean; results?: TestRunResult[]; }
export function TestBuilder({ test, onChange, onRun, running, results }: TestBuilderProps) {
  return <section className="test-builder"><RequestEditor request={test.request} onChange={(request) => onChange({ ...test, request })} /><TestInspector test={test} onChange={onChange} />{onRun && <TestRunner onRun={onRun} running={running} results={results} />}{results && <TestResults results={results} />}</section>;
}
