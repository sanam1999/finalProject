import { Link } from "react-router-dom";
import { PATHS } from '../../Constants/Path'
import {
  FaSearch,
  FaGlobe,
  FaNetworkWired,
  FaBug,
  FaTerminal,
  FaBiohazard,
  FaUserSecret,
  FaTools,
  FaMobileAlt,
  FaToolbox,
  FaBookOpen,
} from "react-icons/fa";
import "./Sidebar.css";


function Sidebar({ type, settype }) {
  const list = [
    { name: "Dashboard", icon: <FaBookOpen />, path: PATHS.dashboard },
    { name: "Information Gathering", icon: <FaSearch />, path: PATHS.informationGathering },
    { name: "Web Application Hacking", icon: <FaGlobe />, path: PATHS.webApplicationHacking },
    { name: "Network Scan", icon: <FaNetworkWired />, path: PATHS.networkScanTool },
    { name: "Exploitation Tools", icon: <FaBug />, path: PATHS.exploitationTools },
    { name: "Reverse Shell & Listener Tools", icon: <FaTerminal />, path: PATHS.reverseShell },
    { name: "Malware Testing Tools", icon: <FaBiohazard />, path: PATHS.malwareTesting },
    { name: "Social Engineering / Phishing", icon: <FaUserSecret />, path: PATHS.socialEngineering },
    { name: "Post Exploitation Tools", icon: <FaTools />, path: PATHS.postExploitation },
    { name: "Mobile Hacking", icon: <FaMobileAlt />, path: PATHS.mobileHacking },
    { name: "All-in-One Toolkits", icon: <FaToolbox />, path: PATHS.allInOneToolkits },
  ];

  return (
    <div className="Sidebar">
      {list.map((item, index) => (
        <Link
          to={item.path}
          key={index}
          className={`Singelitem ${item.name === type ? "active" : ""}`}
          onClick={settype ? () => settype(item.name) : undefined}
        >
          {item.icon}
          <p>{item.name}</p>
        </Link>
      ))}
    </div>
  );
}

export default Sidebar;