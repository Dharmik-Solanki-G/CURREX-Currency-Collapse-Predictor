export const getTierColor = (tier) => {
  if (tier === "CRITICAL") return "#ff1a1a";
  if (tier === "HIGH") return "#ff6600";
  if (tier === "ELEVATED") return "#ffd700";
  if (tier === "MODERATE") return "#00ff41";
  return "#2f2f2f";
};

export const getRiskColorByScore = (score) => {
  if (score >= 80) return "rgba(255,26,26,0.85)";
  if (score >= 60) return "rgba(255,102,0,0.75)";
  if (score >= 40) return "rgba(255,215,0,0.65)";
  if (score >= 20) return "rgba(0,255,65,0.45)";
  return "rgba(30,30,30,0.30)";
};
