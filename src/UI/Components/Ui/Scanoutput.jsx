import { FaNetworkWired, FaShieldAlt, FaExclamationTriangle, FaTerminal } from 'react-icons/fa';
import { ResultCard } from './ScannerCards';

function EmptyState({ icon: Icon, iconStyle, title, sub }) {
    return (
        <div className="vul-empty-state">
            <Icon className="vul-empty-icon" style={iconStyle} />
            <p className="vul-empty-text">{title}</p>
            <p className="vul-empty-sub">{sub}</p>
        </div>
    );
}

export function ScanOutput({ loading, output, searchTerm, selectedScan }) {
    const isArray = Array.isArray(output);

    if (loading) {
        return (
            <div className="vul-loading-state">
                <div className="vul-radar">
                    <div className="vul-radar-ring" />
                    <div className="vul-radar-ring vul-radar-ring--2" />
                    <div className="vul-radar-ring vul-radar-ring--3" />
                    <FaNetworkWired className="vul-radar-icon" />
                </div>
                <p className="vul-loading-text">
                    Scanning <span className="vul-mono">{searchTerm}</span>…
                </p>
                <p className="vul-loading-sub">Running {selectedScan?.label}</p>
            </div>
        );
    }

    if (output === null) {
        return (
            <EmptyState
                icon={FaShieldAlt}
                title="No scan run yet"
                sub="Enter a target above and click Run Scan"
            />
        );
    }

    if (isArray && output.length === 0) {
        return (
            <EmptyState
                icon={FaExclamationTriangle}
                iconStyle={{ color: '#f59e0b' }}
                title="No hosts found"
                sub="Target may be offline or filtered"
            />
        );
    }

    if (isArray) {
        return (
            <div className="vul-results-grid">
                {output.map((item, i) => (
                    <ResultCard key={i} item={item} index={i} />
                ))}
            </div>
        );
    }

    return (
        <div className="vul-raw-output">
            <div className="vul-raw-header">
                <FaTerminal style={{ color: '#3b82f6', fontSize: 12 }} />
                Raw Output
            </div>
            <pre className="vul-pre">{String(output)}</pre>
        </div>
    );
}