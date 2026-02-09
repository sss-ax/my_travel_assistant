console.log("✅ App.jsx 已加载");


import { useState } from "react";
import { Layout, Menu } from "antd";
import Home from "./components/Home";
import Category from "./components/Category";
import Detail from "./components/Detail";
import "./App.css";
import AIChat from "./components/AIChat";


const { Header, Content, Footer } = Layout;

export default function App() {
  const [view, setView] = useState("home");
  const [selectedSpot, setSelectedSpot] = useState(null);

  return (
    <Layout style={{ minHeight: "100vh", background: "#fff" }}>
      {/* 顶部导航栏 */}
      <Header
        style={{
          color: "white",
          fontSize: 20,
          textAlign: "center",
          background: "#001529",
          position: "sticky",
          top: 0,
          zIndex: 1000,
        }}
      >
        深圳虚拟旅游助手
      </Header>

      {/* 导航菜单 */}
      <Menu
        mode="horizontal"
        selectedKeys={[view]}
        items={[
          { key: "home", label: "首页" },
          { key: "category", label: "景点分类" },
          { key: "ai", label: "AI助手" },
        ]}
        onClick={(e) => setView(e.key)}
        style={{
          justifyContent: "center",
          borderBottom: "1px solid #eee",
        }}
      />

      {/* 内容区域（居中显示） */}
      <Content
        style={{
          display: "flex",
          justifyContent: "center",
          alignItems: "flex-start",
          flexGrow: 1,
          background: "#fff",
          padding: "24px 0",
        }}
      >
        <div
          className="main-content"
          style={{
            width: "100%",
            maxWidth: "1200px",
            padding: "0 24px 80px",
            boxSizing: "border-box",
          }}
        >
          {view === "home" && (
            <Home
              onSelectSpot={(spot) => {
                setSelectedSpot(spot);
                setView("detail");
              }}
            />
          )}

          {view === "category" && (
            <Category
              onSelectSpot={(spot) => {
                setSelectedSpot(spot);
                setView("detail");
              }}
            />
          )}

          {view === "detail" && (
            <Detail
              spot={selectedSpot}
              onBack={() => setView("home")}
            />
          )}
          {view === "ai" && <AIChat />}

        </div>
      </Content>

      {/* 底部固定页脚 */}
      <Footer
        style={{
          background: "#001529",
          color: "white",
          textAlign: "center",
          position: "fixed",
          bottom: 0,
          left: 0,
          width: "100%",
          height: "48px",
          lineHeight: "48px",
        }}
      >
        ©2025 基于大语言模型的虚拟旅游助手
      </Footer>
    </Layout>
  );
}
