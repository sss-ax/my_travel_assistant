import { Button } from "antd";

export default function Detail({ spot, onBack }) {
  if (!spot) return null;

  return (
   <div style={{ padding: "24px 40px", maxWidth: "1200px", margin: "0 auto" }}>
      <Button onClick={onBack} type="primary" style={{ marginBottom: 20 }}>
        返回
      </Button>
      <h2>{spot.name}</h2>
      <img
        src={`https://picsum.photos/800/400?${spot.id}`}
        alt={spot.name}
        style={{ width: "100%", borderRadius: "8px", marginBottom: "10px" }}
      />
      <p style={{ fontSize: "16px", lineHeight: 1.6 }}>
        {spot.desc || "这里是景点的详细介绍，包括历史文化、美食、交通等信息。"}
      </p>

      {/* 高德地图嵌入 */}
      <iframe
        title="map"
        src={`https://ditu.amap.com/search?query=${encodeURIComponent(spot.name)}`}
        style={{ width: "100%", height: "400px", border: "none", borderRadius: "8px" }}
      ></iframe>
    </div>
  );
}
