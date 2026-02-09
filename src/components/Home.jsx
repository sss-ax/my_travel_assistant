import { Card, Input } from "antd";
const { Search } = Input;

const spots = [
  {
    id: 1,
    name: "南头古城",
    desc: "古建筑、美食街与文化展示区",
    img: "https://picsum.photos/400/250?1",
  },
  {
    id: 2,
    name: "深圳欢乐谷",
    desc: "大型主题游乐园",
    img: "https://picsum.photos/400/250?2",
  },
  {
    id: 3,
    name: "世界之窗",
    desc: "汇集全球著名地标的主题景区",
    img: "https://picsum.photos/400/250?3",
  },
];

export default function Home({ onSelectSpot }) {
  return (
    <div
      style={{
        textAlign: "center",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
      }}
    >
      <div style={{ maxWidth: "800px", width: "100%" }}>
        <Search
          placeholder="搜索深圳景点..."
          enterButton="搜索"
          style={{ marginBottom: 30 }}
        />
      </div>

      <h2 style={{ fontSize: "24px", fontWeight: "bold", marginBottom: "24px" }}>
        热门推荐
      </h2>

      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center", // ✅ 让卡片整体居中
          gap: "24px",
          maxWidth: "1200px",
        }}
      >
        {spots.map((s) => (
          <Card
            key={s.id}
            hoverable
            style={{
              width: 320,
              borderRadius: 10,
              overflow: "hidden",
              boxShadow: "0 4px 10px rgba(0,0,0,0.1)",
            }}
            cover={<img alt={s.name} src={s.img} style={{ height: 200, objectFit: "cover" }} />}
            onClick={() => onSelectSpot(s)}
          >
            <Card.Meta
              title={<span style={{ fontWeight: "bold", fontSize: "16px" }}>{s.name}</span>}
              description={<span style={{ fontSize: "14px", color: "#555" }}>{s.desc}</span>}
            />
          </Card>
        ))}
      </div>
    </div>
  );
}
