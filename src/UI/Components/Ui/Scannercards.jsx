import { FaServer, FaNetworkWired, FaEthernet, FaWifi } from 'react-icons/fa';
import { DANGER_PORTS } from '../../Constants/Path';

export function PortBadge({ port }) {
    const isDanger = DANGER_PORTS.has(Number(port));
    const color = isDanger ? '#ef4444' : '#22c55e';
    return (
        <span
            className="vul-port-badge"
            style={{
                background: `${color}20`,
                color,
                border: `1px solid ${color}40`,
            }}
        >
            {port}
        </span>
    );
}

function InfoRow({ icon: Icon, label, children }) {
    return (
        <div className="vul-result-row">
            <span className="vul-result-key">
                <Icon style={{ fontSize: 10 }} /> {label}
            </span>
            <span className="vul-result-val">{children}</span>
        </div>
    );
}

export function ResultCard({ item, index }) {
    const ports = item.openPort
        ? (Array.isArray(item.openPort)
            ? item.openPort
            : String(item.openPort).split(',').map(p => p.trim()))
        : [];

    return (
        <div className="vul-result-card" style={{ animationDelay: `${index * 60}ms` }}>
            <div className="vul-result-header">
                <div className="vul-result-index">#{String(index + 1).padStart(2, '0')}</div>
                <div className="vul-result-hostname">
                    <FaServer style={{ color: '#3b82f6', fontSize: 12 }} />
                    {item.hostname || 'Unknown Host'}
                </div>
                <span className="vul-result-status">ONLINE</span>
            </div>

            <div className="vul-result-body">
                <InfoRow icon={FaNetworkWired} label="IP Address">
                    <span className="vul-mono">{item.ip || '—'}</span>
                </InfoRow>
                <InfoRow icon={FaEthernet} label="MAC Address">
                    <span className="vul-mono">{item.mac || '—'}</span>
                </InfoRow>
                <InfoRow icon={FaWifi} label="Open Ports">
                    {ports.length > 0
                        ? ports.map((p, i) => <PortBadge key={i} port={p} />)
                        : <span style={{ color: '#475569' }}>None detected</span>}
                </InfoRow>
            </div>
        </div>
    );
}