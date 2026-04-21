import { useState } from 'react';
import {
    FaSearch, FaNetworkWired, FaShieldAlt,
    FaTerminal, FaExclamationTriangle,
} from 'react-icons/fa';
import { NETWORK_SCAN_TYPES } from '../../Constants/Path';
import { ScanOutput } from '../../Components/Ui/Scanoutput';
import '../commonstyle/style.css';

export default function NetworkScan() {
    const [searchTerm, setSearchTerm] = useState('');
    const [type, setType] = useState('HostDiscovery');
    const [output, setOutput] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const selectedScan = NETWORK_SCAN_TYPES.find(s => s.value === type);

    const runScan = () => {
        if (!searchTerm.trim()) {
            setError('Please enter an IP address or hostname.');
            return;
        }
        setError('');
        setLoading(true);
        setOutput(null);

        window.electron
            .getSimpleObject({ searchTerm, type })
            .then(data => setOutput(data))
            .catch(() => setError('Scan failed. Check target and try again.'))
            .finally(() => setLoading(false));
    };

    const isArray = Array.isArray(output);

    return (
        <div className="vul-root">

            {/* Header */}
            <div className="vul-page-header">
                <div className="vul-page-header-left">
                    <FaShieldAlt className="vul-header-icon" />
                    <div>
                        <h1 className="vul-page-title">Network Scanner</h1>
                        <p className="vul-page-sub">Discover devices, analyze network activity, and monitor connectivity.</p>
                    </div>
                </div>
                {isArray && (
                    <div className="vul-result-summary">
                        <span className="vul-summary-dot" />
                        {output.length} host{output.length !== 1 ? 's' : ''} found
                    </div>
                )}
            </div>

            {/* Controls */}
            <div className="vul-controls-card">
                <div className="vul-controls-row">

                    {/* Target input */}
                    <div className="vul-field">
                        <label className="vul-label">Target IP / Hostname</label>
                        <div className="vul-input-wrap">
                            <FaNetworkWired className="vul-input-icon" />
                            <input
                                className="vul-input"
                                type="text"
                                placeholder="0.0.0.0  or  example.com"
                                value={searchTerm}
                                onChange={e => { setSearchTerm(e.target.value); setError(''); }}
                                onKeyDown={e => e.key === 'Enter' && runScan()}
                            />
                        </div>
                        <p className="none">.</p>
                    </div>

                    {/* Scan type */}
                    <div className="vul-field vul-field-select">
                        <label className="vul-label">Scan Type</label>
                        <div className="vul-input-wrap">
                            <FaTerminal className="vul-input-icon" />
                            <select
                                className="vul-select"
                                value={type}
                                onChange={e => setType(e.target.value)}
                            >
                                {NETWORK_SCAN_TYPES.map(s => (
                                    <option key={s.value} value={s.value}>{s.label}</option>
                                ))}
                            </select>
                        </div>
                        {selectedScan && (
                            <p className="vul-scan-desc">{selectedScan.desc}</p>
                        )}
                    </div>

                    {/* Run button */}
                    <button
                        className={`vul-run-btn${loading ? ' vul-run-btn--loading' : ''}`}
                        onClick={runScan}
                        disabled={loading}
                    >
                        {loading
                            ? <><span className="vul-spinner" /> Scanning…</>
                            : <><FaSearch /> Run Scan</>}
                    </button>
                </div>

                {error && (
                    <div className="vul-error">
                        <FaExclamationTriangle /> {error}
                    </div>
                )}
            </div>

            {/* Output */}
            <div className="vul-output-section">
                <ScanOutput
                    loading={loading}
                    output={output}
                    searchTerm={searchTerm}
                    selectedScan={selectedScan}
                />
            </div>

        </div>
    );
}