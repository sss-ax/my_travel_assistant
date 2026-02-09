import { useState } from "react";
import { Card } from "antd";

const categories = {
  文化: [
    { id: 1, name: "南头古城", desc: "深圳文化地标" },
    { id: 2, name: "大鹏所城", desc: "古代海防要塞遗址" },
  ],
  自然: [
    { id: 3, name: "梧桐山", desc: "登山与自然生态区" },
    { id: 4, name: "仙湖植物园", desc: "植物与湖景结合的自然景点" },
  ],
  美食: [
    { id: 5, name: "东门美食街", desc: "深圳老字号餐饮聚集地" },
    { id: 6, name: "南山海鲜市场", desc: "新鲜海产与本地小吃" },
  ],
};

export default function Category({ onSelectSpot }) {
  const [selectedCat, setSelectedCat] = useState("文化");

  return (
    <div
      style={{
        textAlign: "center",
        display: "flex",
        flexDirection: "column",
        alignItems: "center", // ✅ 整体水平居中
        paddingTop: "20px",
      }}
    >
      {/* 标题 */}
      <h2 style={{ fontSize: "22px", fontWeight: "bold", marginBottom: "16px" }}>
        景点分类
      </h2>

      {/* 分类按钮组 */}
      <div style={{ marginBottom: "20px", display: "flex", gap: "10px" }}>
        {Object.keys(categories).map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCat(cat)}
            style={{
              padding: "6px 14px",
              borderRadius: "6px",
              border: "1px solid #ccc",
              background: cat === selectedCat ? "#1677ff" : "#f5f5f5",
              color: cat === selectedCat ? "#fff" : "#000",
              cursor: "pointer",
              fontWeight: cat === selectedCat ? "bold" : "normal",
              transition: "0.2s ease",
            }}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* 卡片区域 */}
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center", // ✅ 卡片居中显示
          gap: "24px",
          maxWidth: "1000px",
        }}
      >
        {categories[selectedCat].map((s) => (
          <Card
            key={s.id}
            hoverable
            style={{
              width: 280,
              borderRadius: 10,
              overflow: "hidden",
              boxShadow: "0 4px 10px rgba(0,0,0,0.1)",
            }}
            onClick={() => onSelectSpot(s)}
          >
            <Card.Meta
              title={
                <span style={{ fontWeight: "bold", fontSize: "16px" }}>{s.name}</span>
              }
              description={<span style={{ fontSize: "14px", color: "#555" }}>{s.desc}</span>}
            />
          </Card>
        ))}
      </div>
    </div>
  );
}
