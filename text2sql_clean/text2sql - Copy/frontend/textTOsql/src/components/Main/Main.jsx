import "./Main.css";
import { assets } from "../../assets/assets";
import { useContext } from "react";
import { Context } from "../../context/Context";

const Main = () => {
  const {
    input,
    setInput,
    onSent,
    onPDFaction,
    onCSVaction, // New function for CSV tasks
    recentPrompt,
    showResult,
    loading,
    resultData,
    mode,
    selectedFile,
    handleFileSelect,
    handleFileUpload,
  } = useContext(Context);

  // Determine greeting based on mode
  const greetingText =
    mode === "PDF"
      ? "How can I help you with your PDF tasks today?"
      : mode === "CSV"
      ? "How can I assist you with your CSV tasks today?"
      : "How can I assist you with database tasks today?";

  // Function to format the result data, conditionally rendering based on content type
  const formatResultData = (data) => {
    if (data.includes("-")) {
      return (
        <ul>
          {data.split("-").map((item, index) =>
            item.trim() && <li key={index}>{item.trim()}</li>
          )}
        </ul>
      );
    } else if (data.includes("\n")) {
      return data.split("\n").map((paragraph, index) => (
        <p key={index}>{paragraph}</p>
      ));
    } else {
      return <p>{data}</p>;
    }
  };

  return (
    <div className="main">
      <div className="nav">
        <p>Welcome</p>
        <img src={assets.user_icon} alt="UserIcon" />
      </div>
      <div className="main-container">
        {!showResult ? (
          <div className="greet">
            <p>
              <span>Hello, Dev</span>
            </p>
            <p>{greetingText}</p>
          </div>
        ) : (
          <div className="result">
            <div className="result-title">
              <img src={assets.user_icon} alt="UserIcon" />
              <p>{recentPrompt}</p>
            </div>
            <div className="result-data">
              <img src={assets.gemini_icon} alt="GeminiIcon" />
              {loading ? (
                <div className="loader">
                  <hr />
                  <hr />
                  <hr />
                </div>
              ) : (
                <div>{formatResultData(resultData)}</div>
              )}
            </div>
          </div>
        )}

        <div className="main-bottom">
          <div className="search-box">
            <input
              onChange={(event) => setInput(event.target.value)}
              value={input}
              type="text"
              placeholder="Enter a prompt here"
            />
            <div className="search-box-icon">
              {(mode === "PDF" || mode === "CSV") && (
                <div className="gallery-icon-wrapper">
                  <img
                    onClick={() => document.getElementById("fileInput").click()}
                    src={assets.gallery_icon}
                    alt="GalleryIcon"
                  />
                  <input
                    type="file"
                    id="fileInput"
                    accept={mode === "PDF" ? "application/pdf" : "text/csv"}
                    style={{ display: "none" }}
                    onChange={handleFileSelect}
                  />
                </div>
              )}

              <img src={assets.mic_icon} alt="MicIcon" />

              {input || selectedFile ? (
                <img
                  onClick={() => {
                    if (mode === "PDF") {
                      onPDFaction(input);
                    } else if (mode === "CSV" && selectedFile) {
                      onCSVaction(input); // Ensure the input is sent when CSV is selected
                    } else {
                      onSent(input);
                    }
                  }}
                  src={assets.send_icon}
                  alt="SendIcon"
                />
              ) : (
                <img
                  src={assets.send_icon}
                  alt="SendIcon"
                  className="disabled"
                />
              )}
            </div>
          </div>

          {/* Show selected file name or upload status */}
          {selectedFile && (
            <div className="file-info">
              <p>
                Selected {mode}: {selectedFile.name}
              </p>
              <button onClick={handleFileUpload}>Upload {mode}</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Main;
