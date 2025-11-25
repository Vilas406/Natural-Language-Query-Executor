import "./Sidebar.css";
import { assets } from "../../assets/assets";
import { useContext, useState } from "react";
import { Context } from "../../context/Context";

const Sidebar = () => {
  const [sidebarExtended, setSidebarExtended] = useState(false);
  const { onSent, prevPrompts, setRecentPrompt, newChat, mode, setMode, generatePodcast, loading } =
    useContext(Context);

  const loadPrompt = async (prompt) => {
    setRecentPrompt(prompt);
    await onSent(prompt);
  };

  const handleModeChange = (event) => {
    const selectedMode = event.target.value;
    if (selectedMode !== mode) {
      setMode(selectedMode); // Directly set the mode
    }
  };

  return (
    <div className={`sidebar ${sidebarExtended ? "extended" : ""}`}>
      <div className="top">
        <img
          className="menu"
          src={assets.menu_icon}
          alt="Menu Icon"
          onClick={() => setSidebarExtended((prev) => !prev)}
        />

        {/* Mode Dropdown */}
        <div className="mode-dropdown">
          <label htmlFor="mode-select" className="mode-label">
            Mode:
          </label>
          <select id="mode-select" value={mode} onChange={handleModeChange} className="mode-select">
            <option value="Database">Database Mode</option>
            <option value="PDF">PDF Mode</option>
            <option value="CSV">CSV agent</option>
          </select>
        </div>

        {/* New Chat Button */}
        <div onClick={newChat} className="new-chat">
          <img src={assets.plus_icon} alt="New Chat Icon" />
          {sidebarExtended && <p>New Chat</p>}
        </div>

        {/* Recent Prompts */}
        {sidebarExtended && (
          <div className="recent">
            <p className="recent-title">Recent</p>
            {prevPrompts.map((item, index) => (
              <div
                key={index}
                onClick={() => loadPrompt(item)}
                className="recent-entry"
              >
                <img src={assets.message_icon} alt="Message Icon" />
                <p>{item.slice(0, 18)}...</p>
              </div>
            ))}
          </div>
        )}

        {/* Podcast Generator Button - Visible Only in PDF Mode */}
        {/* {mode === "PDF" && (
          <div className="podcast-generator">
            <button onClick={generatePodcast} disabled={loading}>
              {loading ? "Generating Podcast..." : "Generate Podcast"}
            </button>
          </div>
        )} */}
      </div>

      {/* Bottom Section */}
      <div className="bottom">
        <SidebarBottomItem icon={assets.question_icon} label="Help" extended={sidebarExtended} />
        <SidebarBottomItem icon={assets.history_icon} label="Activity" extended={sidebarExtended} />
        <SidebarBottomItem icon={assets.setting_icon} label="Settings" extended={sidebarExtended} />
      </div>
    </div>
  );
};

const SidebarBottomItem = ({ icon, label, extended }) => (
  <div className="bottom-item recent-entry">
    <img src={icon} alt={`${label} Icon`} />
    {extended && <p>{label}</p>}
  </div>
);

export default Sidebar;
