import Navbar from "./Navbar";
import Sidebar from "./Sidebar";

function Layout({
  children,
  activeTab,
  setActiveTab,
  challanCount = 0,
  violationCount = 0,
  onSearch,
  audioEnabled,
  setAudioEnabled,
}) {
  return (
    <div className="d-flex" style={{ minHeight: "100vh", backgroundColor: "var(--bg-primary)" }}>
      {/* Sleek Modern Command Sidebar */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        challanCount={challanCount}
        violationCount={violationCount}
      />

      {/* Main Command Workspace */}
      <div className="flex-grow-1 d-flex flex-column" style={{ minWidth: 0 }}>
        <Navbar
          onSearch={onSearch}
          audioEnabled={audioEnabled}
          setAudioEnabled={setAudioEnabled}
        />

        <main className="p-4 flex-grow-1 overflow-auto">
          {children}
        </main>
      </div>
    </div>
  );
}

export default Layout;
