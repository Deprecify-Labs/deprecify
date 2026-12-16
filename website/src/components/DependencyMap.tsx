import { ArrowRight, Check, FileCode2, GitPullRequest, ScanSearch } from 'lucide-react';

const files = [
  { name: 'src/assistant.py', detail: 'SDK call', tone: 'warning' },
  { name: 'requirements.txt', detail: 'Pinned version', tone: 'accent' },
  { name: 'tests/test_chat.py', detail: 'Test coverage', tone: 'success' },
] as const;

/** A small, original illustration of Deprecify's scan-to-review workflow. */
export function DependencyMap() {
  return (
    <figure className="workflow-figure" aria-labelledby="workflow-figure-title">
      <figcaption id="workflow-figure-title" className="workflow-caption">
        <span className="workflow-caption-dot" aria-hidden="true" />
        Workflow preview · local-first analysis
      </figcaption>

      <div className="workflow-canvas">
        <svg className="workflow-lines" viewBox="0 0 900 240" fill="none" aria-hidden="true">
          <path className="workflow-line" d="M210 120h190" />
          <path className="workflow-line workflow-line-secondary" d="M500 120h190" />
          <circle className="workflow-pulse workflow-pulse-one" cx="300" cy="120" r="4" />
          <circle className="workflow-pulse workflow-pulse-two" cx="600" cy="120" r="4" />
        </svg>

        <div className="workflow-node workflow-source">
          <span className="workflow-icon workflow-icon-source"><FileCode2 size={18} aria-hidden="true" /></span>
          <span className="workflow-node-label">SDK change</span>
          <code>openai 0.x → 1.x</code>
          <span className="workflow-node-note">Breaking API update</span>
        </div>

        <div className="workflow-node workflow-engine">
          <span className="workflow-icon workflow-icon-engine"><ScanSearch size={18} aria-hidden="true" /></span>
          <span className="workflow-node-label">Deprecify</span>
          <span className="workflow-engine-copy">Find the call sites.<br />Explain what changed.</span>
          <span className="workflow-engine-status"><Check size={13} aria-hidden="true" /> Local analysis</span>
        </div>

        <div className="workflow-node workflow-result">
          <div className="workflow-result-heading">
            <span className="workflow-icon workflow-icon-result"><GitPullRequest size={18} aria-hidden="true" /></span>
            <span><span className="workflow-node-label">Your repository</span><span className="workflow-node-note">Review the proposed update</span></span>
          </div>
          <div className="workflow-file-list">
            {files.map((file) => (
              <div className="workflow-file" key={file.name}>
                <FileCode2 size={14} aria-hidden="true" />
                <code>{file.name}</code>
                <span className={`workflow-file-tag workflow-file-${file.tone}`}>{file.detail}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="workflow-footnote">
        <span>Scan</span><ArrowRight size={14} aria-hidden="true" /><span>Check</span><ArrowRight size={14} aria-hidden="true" /><span>Review</span>
        <span className="workflow-footnote-end">You stay in control of every change.</span>
      </div>
    </figure>
  );
}
