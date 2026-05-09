import { useEffect, useRef } from "react";

const THREE_CDN = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";

export default function RadarChart({ conflictScore, fxScore, reserveScore }) {
  const containerRef = useRef(null);

  useEffect(() => {
    let mounted = true;
    let renderer;
    const draw = () => {
      const THREE = window.THREE;
      if (!THREE || !containerRef.current || !mounted) return;
      containerRef.current.innerHTML = "";
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(75, 1, 0.1, 1000);
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      renderer.setSize(280, 280);
      renderer.setClearColor(0x000000, 0);
      containerRef.current.appendChild(renderer.domElement);
      const radius = 1.2;
      const values = [conflictScore / 100, fxScore / 100, reserveScore / 100];
      for (let ring = 1; ring <= 5; ring += 1) {
        const geo = new THREE.BufferGeometry();
        const pts = [];
        for (let i = 0; i <= 3; i += 1) {
          const a = (i / 3) * Math.PI * 2 - Math.PI / 2;
          pts.push(new THREE.Vector3(Math.cos(a) * (ring / 5) * radius, Math.sin(a) * (ring / 5) * radius, 0));
        }
        geo.setFromPoints(pts);
        scene.add(new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0x2a2a2a, transparent: true, opacity: 0.6 })));
      }
      const dataPts = values.map((v, i) => {
        const a = (i / 3) * Math.PI * 2 - Math.PI / 2;
        return new THREE.Vector3(Math.cos(a) * v * radius, Math.sin(a) * v * radius, 0);
      });
      dataPts.push(dataPts[0]);
      const dataGeo = new THREE.BufferGeometry().setFromPoints(dataPts);
      scene.add(new THREE.Line(dataGeo, new THREE.LineBasicMaterial({ color: 0xff8c00 })));
      camera.position.z = 2.5;
      let t0 = performance.now();
      const render = () => {
        if (!mounted) return;
        const progress = Math.min((performance.now() - t0) / 800, 1);
        scene.scale.set(progress, progress, progress);
        renderer.render(scene, camera);
        requestAnimationFrame(render);
      };
      render();
    };
    if (!window.THREE) {
      const s = document.createElement("script");
      s.src = THREE_CDN;
      s.onload = draw;
      document.body.appendChild(s);
    } else draw();
    return () => {
      mounted = false;
      if (renderer) renderer.dispose();
    };
  }, [conflictScore, fxScore, reserveScore]);

  return <div ref={containerRef} style={{ width: 280, height: 280 }} />;
}
