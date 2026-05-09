import { useEffect, useMemo, useRef } from "react";
import Globe from "globe.gl";
import { getRiskColorByScore } from "../utils/riskColors";

export default function GlobeMap({ currencies, setSelectedCurrency }) {
  const ref = useRef(null);
  const globeInstance = useRef(null);

  const points = useMemo(
    () =>
      currencies.map((c) => ({
        lat: c.lat,
        lng: c.lng,
        size: Math.max(c.final_risk_score / 80, 0.1),
        color: getRiskColorByScore(c.final_risk_score),
        code: c.currency_code,
        country_name: c.country_name,
        score: c.final_risk_score,
      })),
    [currencies]
  );

  useEffect(() => {
    if (!ref.current || globeInstance.current) return;
    const g = Globe()(ref.current)
      .globeImageUrl("//unpkg.com/three-globe/example/img/earth-dark.jpg")
      .bumpImageUrl("//unpkg.com/three-globe/example/img/earth-topology.png")
      .backgroundColor("#0a0a0a")
      .atmosphereColor("#ff8c00")
      .atmosphereAltitude(0.15)
      .pointsData([])
      .pointColor("color")
      .pointAltitude((d) => (d.score || 0) / 800)
      .pointRadius(0.4)
      .onPointClick((d) => setSelectedCurrency(d.code))
      .pointLabel((d) => `${d.country_name} ${Number(d.score).toFixed(1)}`);
    g.controls().autoRotate = true;
    g.controls().autoRotateSpeed = 0.2;
    globeInstance.current = g;
  }, [setSelectedCurrency]);

  useEffect(() => {
    if (globeInstance.current) globeInstance.current.pointsData(points);
  }, [points]);

  return <div ref={ref} className="globe-container" />;
}
