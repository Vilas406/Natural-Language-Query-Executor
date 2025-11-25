import { createContext, useState } from "react";

export const Context = createContext();

const ContextProvider = (props) => {
  const [input, setInput] = useState("");
  const [recentPrompt, setRecentPrompt] = useState("");
  const [prevPrompts, setPrevPrompts] = useState([]);
  const [showResult, setShowResult] = useState(false);
  const [loading, setLoading] = useState(false);
  const [resultData, setResultData] = useState("");
  const [mode, setMode] = useState("Database");
  const [selectedFile, setSelectedFile] = useState(null);

  // Toggle mode function
  const toggleMode = () => {
    setMode((prevMode) => {
      if (prevMode === "Database") return "PDF";
      if (prevMode === "PDF") return "Podcast";
      if (prevMode === "Podcast") return "CSV";
      return "Database";
    });
  };

  // Handle file selection and validation
  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (mode === "PDF" && file.type === "application/pdf") {
        setSelectedFile(file);
      } else if (mode === "CSV" && file.type === "text/csv") {
        setSelectedFile(file);
      } else {
        alert(`Please upload a valid ${mode} file.`);
      }
    }
  };

  // Handle file upload for CSV or PDF
  const handleFileUpload = async () => {
    if (!selectedFile) {
      alert("No file selected for upload.");
      return;
    }

    const endpoint =
      mode === "PDF"
        ? "http://localhost:8000/api/upload-pdf/"
        : "http://localhost:8000/api/csv_upload/";

    const formData = new FormData();
    formData.append(mode.toLowerCase(), selectedFile);

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      console.log(`File uploaded successfully for ${mode} mode:`, data);
      setResultData(`File uploaded successfully for ${mode} mode.`);
    } catch (error) {
      console.error(`Error uploading file for ${mode} mode:`, error);
      setResultData("Error occurred while uploading the file. Please try again.");
    }
  };

  // Start a new chat
  const newChat = () => {
    setLoading(false);
    setShowResult(false);
    setInput("");
    setResultData("");
    setRecentPrompt("");
  };

  // Send prompt and handle response
  const onSent = async (prompt) => {
    setResultData(""); // Reset previous results
    setLoading(true);
    setShowResult(true);

    const userInput = prompt || input; // Use the provided prompt or the current input
    setRecentPrompt(userInput);
    setPrevPrompts((prev) => [...prev, userInput]);

    try {
      let endpoint = "http://localhost:8000/api/chat/"; // Default endpoint

      if (mode === "PDF") {
        endpoint = "http://localhost:8000/api/query-pdf/";
      } else if (mode === "Podcast") {
        endpoint = "http://localhost:8000/api/podcast/";
      } else if (mode === "CSV" && selectedFile) {
        // Make sure selectedFile is passed with the CSV query
        endpoint = "http://localhost:8000/api/csv_agent/";
      }

      const body =
        mode === "CSV"
          ? { prompt: userInput, file: selectedFile?.name } // Use file name for CSV task
          : { prompt: userInput };

      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
      });

      const data = await response.json();

      if (data.response) {
        setResultData(data.response);
      } else {
        setResultData("No response received from the server.");
      }
    } catch (error) {
      console.error(`Error fetching response for ${mode} mode:`, error);
      setResultData("Error occurred. Please try again.");
    } finally {
      setLoading(false);
      setInput("");
    }
  };
  // Function for CSV-related prompts
  const onCSVaction = async (prompt) => {
    setResultData(""); // Reset previous results
    setLoading(true);
    setShowResult(true);

    const userInput = prompt || input; // Use the provided prompt or the current input
    setRecentPrompt(userInput);
    setPrevPrompts((prev) => [...prev, userInput]);

    try {
        if (!selectedFile) {
            setResultData("Please upload a CSV file first.");
            setLoading(false); // Stop loading if no file is selected
            return;
        }

        // Make sure the CSV file is selected and its name is passed with the prompt
        const response = await fetch("http://localhost:8000/api/csv_agent/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                query: userInput, // Send the query parameter correctly
                file: selectedFile?.name, // Send the selected file's name with the request
            }),
        });

        if (!response.ok) {
            // Check if response status is not OK (status code 200)
            const errorMessage = `Server responded with status: ${response.status}`;
            console.error(errorMessage);
            throw new Error(errorMessage);
        }

        const data = await response.json();

        if (data.response) {
            // Directly set the result data
            setResultData(data.response);
        } else {
            console.warn("No response received from the server.");
            setResultData("No response received from the server.");
        }
    } catch (error) {
        console.error("Error fetching CSV response:", error.message || error);
        setResultData("Error occurred while processing your request. Please try again.");
    } finally {
        setLoading(false);
        setInput(""); // Reset input field
    }
};

  
  const onPDFaction = async (prompt) => {
    setResultData(""); // Reset previous results
    setLoading(true);
    setShowResult(true);
  
    const userInput = prompt || input; // Use the provided prompt or the current input
    setRecentPrompt(userInput);
    setPrevPrompts((prev) => [...prev, userInput]);
  
    try {
        const response = await fetch("http://localhost:8000/api/query-pdf/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ prompt: userInput }),
        });

        if (!response.ok) {
            // Check if response status is not OK (status code 200)
            const errorMessage = `Server responded with status: ${response.status}`;
            console.error(errorMessage);
            throw new Error(errorMessage);
        }

        const data = await response.json();

        if (data.response) {
            // Directly set the result data
            setResultData(data.response);
        } else {
            console.warn("No response received from the server.");
            setResultData("No response received from the server.");
        }
    } catch (error) {
        console.error("Error fetching PDF response:", error.message || error);
        setResultData("Error occurred while processing your request. Please try again.");
    } finally {
        setLoading(false);
        setInput(""); // Reset input field
    }
};

  const contextValue = {
    input,
    setInput,
    recentPrompt,
    setRecentPrompt,
    prevPrompts,
    setPrevPrompts,
    showResult,
    loading,
    resultData,
    onSent,
    newChat,
    mode,
    toggleMode,
    setMode,
    selectedFile,
    handleFileSelect,
    handleFileUpload,
    onCSVaction,
    onPDFaction
  };

  return (
    <Context.Provider value={contextValue}>
      {props.children}
    </Context.Provider>
  );
};

export default ContextProvider;
