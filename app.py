import streamlit as st
import streamlit.components.v1 as components


APP_TITLE = "Mobile Phone Technology"

VIEWER_HTML = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Interactive 360-degree phone viewer</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      color-scheme: dark;
      font-family: "Figtree", sans-serif;
      background: #0b1118;
      color: #eef3f8;
    }
    * { box-sizing: border-box; }
    body {
      width: 100%;
      height: 100vh;
      min-height: 580px;
      margin: 0;
      overflow: hidden;
      background: #0b1118;
      font-family: "Figtree", sans-serif;
    }
    button { font: inherit; }
    #viewer {
      position: relative;
      width: 100%;
      height: 100%;
      min-height: 580px;
      overflow: hidden;
      isolation: isolate;
      background:
        radial-gradient(ellipse at 50% 49%, rgba(52, 72, 94, .36), transparent 43%),
        linear-gradient(145deg, #121b26, #0b1118 68%);
    }
    #scene {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      touch-action: none;
      cursor: grab;
    }
    #scene.dragging { cursor: grabbing; }
    .viewer-top {
      position: absolute;
      z-index: 2;
      top: 20px;
      right: 24px;
      left: 24px;
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 18px;
      pointer-events: none;
    }
    .viewer-heading { pointer-events: auto; }
    .eyebrow {
      margin-bottom: 5px;
      color: #8fa2b8;
      font-size: 11px;
      font-weight: 600;
      letter-spacing: .02em;
    }
    .viewer-heading h2 {
      margin: 0;
      color: #f5f7fa;
      font-size: 19px;
      font-weight: 600;
      letter-spacing: -.025em;
    }
    .viewer-heading p {
      margin: 5px 0 0;
      color: #9aa8b8;
      font-size: 12px;
    }
    .finish-panel {
      display: flex;
      align-items: center;
      gap: 9px;
      padding: 9px 11px;
      border: 1px solid rgba(202, 216, 233, .12);
      border-radius: 12px;
      background: rgba(15, 23, 33, .72);
      box-shadow: 0 8px 26px rgba(0,0,0,.18);
      pointer-events: auto;
      backdrop-filter: blur(14px);
    }
    .finish-label {
      margin-right: 2px;
      color: #9aa8b8;
      font-size: 11px;
    }
    .finish {
      display: grid;
      width: 25px;
      height: 25px;
      place-items: center;
      border: 1px solid rgba(255,255,255,.35);
      border-radius: 50%;
      padding: 0;
      cursor: pointer;
      box-shadow: inset 0 1px 2px rgba(255,255,255,.2), 0 1px 4px rgba(0,0,0,.35);
      transition: transform .18s ease, outline-color .18s ease;
    }
    .finish:hover { transform: translateY(-2px); }
    .finish[aria-pressed="true"] {
      outline: 2px solid #d8e6f4;
      outline-offset: 3px;
    }
    .finish[data-finish="graphite"] { background: linear-gradient(145deg, #69727e, #202833); }
    .finish[data-finish="silver"] { background: linear-gradient(145deg, #f1f3f5, #9aa4af); }
    .finish[data-finish="blue"] { background: linear-gradient(145deg, #4984c2, #172c4d); }
    .finish[data-finish="sage"] { background: linear-gradient(145deg, #9aa995, #465b51); }
    .finish-name {
      min-width: 53px;
      color: #d7e0e9;
      font-size: 11px;
    }
    .viewer-bottom {
      position: absolute;
      z-index: 2;
      right: 22px;
      bottom: 17px;
      left: 22px;
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: end;
      gap: 12px;
    }
    .view-controls, .utility-controls {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 6px;
      border: 1px solid rgba(202, 216, 233, .12);
      border-radius: 13px;
      background: rgba(15, 23, 33, .78);
      box-shadow: 0 8px 26px rgba(0,0,0,.2);
      backdrop-filter: blur(14px);
    }
    .view-controls { justify-self: start; }
    .utility-controls { justify-self: end; }
    .control-button {
      min-height: 34px;
      border: 1px solid transparent;
      border-radius: 8px;
      padding: 0 11px;
      background: transparent;
      color: #aab8c7;
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: background .18s ease, color .18s ease, border-color .18s ease;
    }
    .control-button:hover {
      border-color: rgba(202,216,233,.13);
      background: rgba(255,255,255,.07);
      color: #f4f7fa;
    }
    .control-button.active {
      background: #dce8f4;
      color: #152131;
      font-weight: 600;
    }
    .control-button.icon {
      width: 34px;
      min-width: 34px;
      padding: 0;
      font-size: 17px;
    }
    .control-button.auto-on {
      border-color: rgba(122, 178, 153, .24);
      color: #a6d8bc;
    }
    .rotation-readout {
      justify-self: center;
      padding: 8px 12px;
      border: 1px solid rgba(202,216,233,.12);
      border-radius: 10px;
      background: rgba(15,23,33,.72);
      color: #bdc9d6;
      font-size: 11px;
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
      backdrop-filter: blur(14px);
    }
    .interaction-hint {
      position: absolute;
      z-index: 1;
      bottom: 76px;
      left: 50%;
      color: rgba(181,195,210,.62);
      font-size: 11px;
      transform: translateX(-50%);
      white-space: nowrap;
      pointer-events: none;
    }
    .viewer-error {
      position: absolute;
      z-index: 3;
      top: 50%;
      left: 50%;
      width: min(390px, calc(100% - 36px));
      border: 1px solid rgba(202,216,233,.16);
      border-radius: 14px;
      padding: 18px 20px;
      background: rgba(15,23,33,.94);
      color: #d7e0e9;
      font-size: 13px;
      line-height: 1.6;
      text-align: center;
      transform: translate(-50%, -50%);
      box-shadow: 0 16px 40px rgba(0,0,0,.32);
    }
    .viewer-error strong {
      display: block;
      margin-bottom: 5px;
      color: #f4f7fa;
      font-size: 15px;
    }
    .unavailable .finish-panel,
    .unavailable .viewer-bottom,
    .unavailable .interaction-hint {
      visibility: hidden;
    }
    [hidden] { display: none !important; }
    @media (max-width: 700px) {
      body, #viewer { min-height: 580px; }
      .viewer-top { top: 15px; right: 14px; left: 14px; }
      .viewer-heading h2 { font-size: 16px; }
      .viewer-heading p { max-width: 180px; line-height: 1.4; }
      .finish-panel { gap: 7px; padding: 8px; }
      .finish-label, .finish-name { display: none; }
      .finish { width: 23px; height: 23px; }
      .viewer-bottom {
        right: 10px;
        bottom: 12px;
        left: 10px;
        grid-template-columns: 1fr auto;
        gap: 8px;
      }
      .view-controls { grid-column: 1 / -1; justify-self: center; }
      .utility-controls { grid-column: 2; grid-row: 2; }
      .rotation-readout { grid-column: 1; grid-row: 2; justify-self: start; }
      .control-button { min-height: 32px; padding: 0 9px; font-size: 11px; }
      .control-button.icon { width: 32px; min-width: 32px; }
      .interaction-hint { bottom: 112px; font-size: 10px; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior: auto !important; }
      .finish, .control-button { transition: none; }
    }
  </style>
</head>
<body>
  <main id="viewer" aria-label="Interactive 360-degree phone viewer">
    <canvas id="scene" aria-label="Three-dimensional smartphone product model"></canvas>
    <header class="viewer-top">
      <div class="viewer-heading">
        <div class="eyebrow">Interactive product view</div>
        <h2>Explore the device</h2>
        <p id="viewerSubtitle">Drag to inspect the design from every angle.</p>
      </div>
      <div class="finish-panel" aria-label="Choose a device finish">
        <span class="finish-label">Finish</span>
        <button class="finish" data-finish="graphite" aria-label="Graphite finish" aria-pressed="true"></button>
        <button class="finish" data-finish="silver" aria-label="Silver finish" aria-pressed="false"></button>
        <button class="finish" data-finish="blue" aria-label="Deep blue finish" aria-pressed="false"></button>
        <button class="finish" data-finish="sage" aria-label="Sage finish" aria-pressed="false"></button>
        <span class="finish-name" id="finishName">Graphite</span>
      </div>
    </header>
    <div class="viewer-error" id="viewerError" role="status" hidden>
      <strong>3D viewer unavailable</strong>
      Allow access to cdnjs.cloudflare.com and reload the page to load the interactive model.
    </div>
    <div class="interaction-hint">Drag to rotate · Scroll to zoom · Select a view below</div>
    <footer class="viewer-bottom">
      <nav class="view-controls" aria-label="Preset phone views">
        <button class="control-button view-button active" data-view="front">Front</button>
        <button class="control-button view-button" data-view="right">Right</button>
        <button class="control-button view-button" data-view="back">Back</button>
        <button class="control-button view-button" data-view="left">Left</button>
        <button class="control-button view-button" data-view="top">Top</button>
      </nav>
      <output class="rotation-readout" id="rotationReadout">Rotation 000°</output>
      <div class="utility-controls" aria-label="Viewer controls">
        <button class="control-button icon" id="zoomOut" aria-label="Zoom out">−</button>
        <button class="control-button icon" id="zoomIn" aria-label="Zoom in">+</button>
        <button class="control-button auto-on" id="autoToggle" aria-pressed="true">Auto-rotate on</button>
      </div>
    </footer>
  </main>
  <script
    src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
    onerror="document.getElementById('viewerError').hidden = false; document.getElementById('viewer').classList.add('unavailable'); document.getElementById('viewerSubtitle').textContent = 'Check your connection to load the interactive product model.';">
  </script>
  <script>
    (() => {
      const viewer = document.getElementById("viewer");
      const viewerError = document.getElementById("viewerError");
      function showViewerError(message) {
        viewerError.hidden = false;
        viewer.classList.add("unavailable");
        document.getElementById("viewerSubtitle").textContent = message;
      }
      if (!window.THREE) {
        showViewerError("Check your connection to load the interactive product model.");
        return;
      }
      const canvas = document.getElementById("scene");
      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const scene = new THREE.Scene();
      scene.background = new THREE.Color("#0b1118");
      scene.fog = new THREE.Fog("#0b1118", 10, 22);

      const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 60);
      camera.position.set(0, 0.1, 6.7);
      camera.lookAt(0, 0, 0);

      let renderer;
      try {
        renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
      } catch (error) {
        showViewerError("This browser could not start WebGL. Try a browser with hardware acceleration enabled.");
        return;
      }
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.outputEncoding = THREE.sRGBEncoding;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.12;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;

      scene.add(new THREE.HemisphereLight(0xc8dcf4, 0x202936, 1.55));
      scene.add(new THREE.AmbientLight(0x879bb2, 0.45));

      const keyLight = new THREE.DirectionalLight(0xffffff, 3.2);
      keyLight.position.set(-3.8, 6, 5);
      keyLight.castShadow = true;
      keyLight.shadow.mapSize.set(1024, 1024);
      keyLight.shadow.camera.left = -4;
      keyLight.shadow.camera.right = 4;
      keyLight.shadow.camera.top = 5;
      keyLight.shadow.camera.bottom = -4;
      keyLight.shadow.bias = -0.0004;
      keyLight.shadow.radius = 5;
      scene.add(keyLight);

      const rimLight = new THREE.DirectionalLight(0x8ebdf0, 2.2);
      rimLight.position.set(4, 2, -4);
      scene.add(rimLight);

      const fillLight = new THREE.DirectionalLight(0xffe6ca, 0.8);
      fillLight.position.set(2, -1, 4);
      scene.add(fillLight);

      const ground = new THREE.Mesh(
        new THREE.PlaneGeometry(200, 200),
        new THREE.MeshStandardMaterial({ color: 0x101720, roughness: 0.88, metalness: 0.06 })
      );
      ground.rotation.x = -Math.PI / 2;
      ground.position.y = -1.67;
      ground.receiveShadow = true;
      scene.add(ground);

      function makeGroundShadow() {
        const shadowCanvas = document.createElement("canvas");
        shadowCanvas.width = 256;
        shadowCanvas.height = 128;
        const context = shadowCanvas.getContext("2d");
        const gradient = context.createRadialGradient(128, 64, 5, 128, 64, 64);
        gradient.addColorStop(0, "rgba(0,0,0,0.42)");
        gradient.addColorStop(0.45, "rgba(0,0,0,0.19)");
        gradient.addColorStop(1, "rgba(0,0,0,0)");
        context.fillStyle = gradient;
        context.fillRect(0, 0, 256, 128);
        const texture = new THREE.CanvasTexture(shadowCanvas);
        const shadow = new THREE.Mesh(
          new THREE.PlaneGeometry(2.7, 1.25),
          new THREE.MeshBasicMaterial({ map: texture, transparent: true, depthWrite: false })
        );
        shadow.rotation.x = -Math.PI / 2;
        shadow.position.set(0, -1.65, 0);
        scene.add(shadow);
      }
      makeGroundShadow();

      function roundedShape(width, height, radius) {
        const x = -width / 2;
        const y = -height / 2;
        const shape = new THREE.Shape();
        shape.moveTo(x + radius, y);
        shape.lineTo(x + width - radius, y);
        shape.quadraticCurveTo(x + width, y, x + width, y + radius);
        shape.lineTo(x + width, y + height - radius);
        shape.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
        shape.lineTo(x + radius, y + height);
        shape.quadraticCurveTo(x, y + height, x, y + height - radius);
        shape.lineTo(x, y + radius);
        shape.quadraticCurveTo(x, y, x + radius, y);
        return shape;
      }

      function shapeMesh(width, height, radius, material, z) {
        const mesh = new THREE.Mesh(
          new THREE.ShapeGeometry(roundedShape(width, height, radius), 8),
          material
        );
        mesh.position.z = z;
        return mesh;
      }

      function drawScreenTexture() {
        const screenCanvas = document.createElement("canvas");
        screenCanvas.width = 512;
        screenCanvas.height = 1120;
        const ctx = screenCanvas.getContext("2d");
        const background = ctx.createLinearGradient(0, 0, 512, 1120);
        background.addColorStop(0, "#1c4865");
        background.addColorStop(0.47, "#17243e");
        background.addColorStop(1, "#101727");
        ctx.fillStyle = background;
        ctx.fillRect(0, 0, 512, 1120);

        const glow = ctx.createRadialGradient(365, 530, 15, 270, 570, 430);
        glow.addColorStop(0, "rgba(80, 175, 198, .78)");
        glow.addColorStop(0.42, "rgba(91, 120, 194, .34)");
        glow.addColorStop(1, "rgba(17, 26, 47, 0)");
        ctx.fillStyle = glow;
        ctx.fillRect(0, 160, 512, 700);
        ctx.strokeStyle = "rgba(211, 239, 247, .18)";
        ctx.lineWidth = 2;
        [126, 158, 194].forEach((radius, index) => {
          ctx.beginPath();
          ctx.arc(285, 570, radius, -0.8 + index * 0.12, Math.PI * 1.55);
          ctx.stroke();
        });

        ctx.fillStyle = "rgba(255,255,255,.94)";
        ctx.font = "500 86px Figtree, sans-serif";
        ctx.fillText("9:41", 48, 180);
        ctx.fillStyle = "rgba(235,243,250,.72)";
        ctx.font = "500 22px Figtree, sans-serif";
        ctx.fillText("Monday, 20 December", 52, 218);
        ctx.fillStyle = "rgba(255,255,255,.86)";
        ctx.font = "500 25px Figtree, sans-serif";
        ctx.fillText("A clearer view of what matters.", 42, 812);

        const appColors = ["#4fa982", "#8695a3", "#5a8fd0", "#568bc5"];
        const appSymbols = ["☎", "◉", "◇", "✉"];
        const appWidth = 72;
        const gap = 25;
        const total = appWidth * 4 + gap * 3;
        const startX = (512 - total) / 2;
        appColors.forEach((color, index) => {
          const x = startX + index * (appWidth + gap);
          ctx.fillStyle = "rgba(235,243,250,.15)";
          ctx.beginPath();
          ctx.roundRect(x, 980, appWidth, appWidth, 20);
          ctx.fill();
          ctx.fillStyle = color;
          ctx.beginPath();
          ctx.roundRect(x + 5, 985, appWidth - 10, appWidth - 10, 17);
          ctx.fill();
          ctx.fillStyle = "#ffffff";
          ctx.font = "500 31px Figtree, sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillText(appSymbols[index], x + appWidth / 2, 1016);
        });
        ctx.textAlign = "left";
        ctx.textBaseline = "alphabetic";

        const texture = new THREE.CanvasTexture(screenCanvas);
        texture.encoding = THREE.sRGBEncoding;
        texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
        return texture;
      }

      const phone = new THREE.Group();
      phone.position.y = 0.04;
      scene.add(phone);

      const finishOptions = {
        graphite: { name: "Graphite", frame: "#505b68", back: "#303a47" },
        silver: { name: "Silver", frame: "#bcc4cb", back: "#aeb8c2" },
        blue: { name: "Deep blue", frame: "#294d78", back: "#183454" },
        sage: { name: "Sage", frame: "#70877b", back: "#536c61" }
      };
      const metalMaterial = new THREE.MeshStandardMaterial({
        color: finishOptions.graphite.frame,
        metalness: 0.88,
        roughness: 0.23
      });
      const frameGeometry = new THREE.ExtrudeGeometry(roundedShape(1.58, 3.24, 0.24), {
        depth: 0.17,
        bevelEnabled: true,
        bevelSegments: 5,
        steps: 1,
        bevelSize: 0.025,
        bevelThickness: 0.025,
        curveSegments: 12
      });
      frameGeometry.translate(0, 0, -0.085);
      const frame = new THREE.Mesh(frameGeometry, metalMaterial);
      frame.castShadow = true;
      frame.receiveShadow = true;
      phone.add(frame);

      const screenTexture = drawScreenTexture();
      const screen = shapeMesh(
        1.42,
        3.08,
        0.18,
        new THREE.MeshPhysicalMaterial({
          map: screenTexture,
          roughness: 0.2,
          metalness: 0.04,
          clearcoat: 0.88,
          clearcoatRoughness: 0.14
        }),
        0.107
      );
      screen.castShadow = false;
      phone.add(screen);

      const screenBezel = shapeMesh(
        1.45,
        3.11,
        0.2,
        new THREE.MeshStandardMaterial({ color: 0x080c12, roughness: 0.24, metalness: 0.12 }),
        0.096
      );
      phone.add(screenBezel);

      const notch = shapeMesh(
        0.34,
        0.075,
        0.038,
        new THREE.MeshStandardMaterial({ color: 0x05080d, roughness: 0.24, metalness: 0.1 }),
        0.116
      );
      notch.position.y = 1.49;
      phone.add(notch);
      const frontCamera = new THREE.Mesh(
        new THREE.CircleGeometry(0.018, 24),
        new THREE.MeshBasicMaterial({ color: 0x54718c })
      );
      frontCamera.position.set(0.095, 1.49, 0.118);
      phone.add(frontCamera);

      const backDetails = new THREE.Group();
      backDetails.rotation.y = Math.PI;
      phone.add(backDetails);
      const backMaterial = new THREE.MeshPhysicalMaterial({
        color: finishOptions.graphite.back,
        metalness: 0.24,
        roughness: 0.28,
        clearcoat: 0.82,
        clearcoatRoughness: 0.18,
        side: THREE.DoubleSide
      });
      const backPanel = shapeMesh(1.43, 3.08, 0.19, backMaterial, 0.097);
      backPanel.castShadow = true;
      backDetails.add(backPanel);

      const cameraPlate = shapeMesh(
        0.9,
        0.94,
        0.17,
        new THREE.MeshStandardMaterial({
          color: 0x202832,
          metalness: 0.58,
          roughness: 0.28,
          side: THREE.DoubleSide
        }),
        0.111
      );
      cameraPlate.position.set(-0.2, 1.02, 0);
      backDetails.add(cameraPlate);

      const lensMaterials = [
        new THREE.MeshStandardMaterial({ color: 0x111925, metalness: 0.55, roughness: 0.2, side: THREE.DoubleSide }),
        new THREE.MeshStandardMaterial({ color: 0x1d3145, metalness: 0.65, roughness: 0.16, side: THREE.DoubleSide }),
        new THREE.MeshStandardMaterial({ color: 0x0b121c, metalness: 0.5, roughness: 0.18, side: THREE.DoubleSide })
      ];
      const lensPositions = [[-0.42, 1.27], [-0.01, 1.27], [-0.42, 0.87]];
      lensPositions.forEach((position, index) => {
        const ring = new THREE.Mesh(
          new THREE.TorusGeometry(0.145, 0.024, 10, 32),
          new THREE.MeshStandardMaterial({ color: 0xadb7c2, metalness: 0.88, roughness: 0.22 })
        );
        ring.position.set(position[0], position[1], 0.139);
        backDetails.add(ring);

        const lens = new THREE.Mesh(new THREE.CircleGeometry(0.119, 32), lensMaterials[index]);
        lens.position.set(position[0], position[1], 0.14);
        backDetails.add(lens);

        const reflection = new THREE.Mesh(
          new THREE.CircleGeometry(0.036, 20),
          new THREE.MeshBasicMaterial({ color: 0x7393ad, transparent: true, opacity: 0.7 })
        );
        reflection.position.set(position[0] - 0.035, position[1] + 0.04, 0.142);
        backDetails.add(reflection);
      });

      const flash = new THREE.Mesh(
        new THREE.CircleGeometry(0.043, 24),
        new THREE.MeshBasicMaterial({ color: 0xf3e7c9 })
      );
      flash.position.set(0.01, 0.87, 0.14);
      backDetails.add(flash);
      const logo = new THREE.Mesh(
        new THREE.CircleGeometry(0.13, 40),
        new THREE.MeshStandardMaterial({ color: 0xc3cbd2, metalness: 0.8, roughness: 0.3 })
      );
      logo.position.set(0.12, 0, 0.108);
      backDetails.add(logo);

      const buttonMaterial = new THREE.MeshStandardMaterial({
        color: finishOptions.graphite.frame,
        metalness: 0.9,
        roughness: 0.2
      });
      function addSideButton(x, y, height, material = buttonMaterial) {
        const button = new THREE.Mesh(new THREE.BoxGeometry(0.055, height, 0.09), material);
        button.position.set(x, y, 0);
        button.castShadow = true;
        phone.add(button);
      }
      addSideButton(-0.806, 0.92, 0.34);
      addSideButton(-0.806, 0.49, 0.23);
      addSideButton(0.806, 0.73, 0.5);

      const orientation = { yaw: 0, pitch: 0, targetYaw: 0, targetPitch: 0, animating: false };
      let autoRotate = !reducedMotion;
      let zoom = 6.7;
      let pointerDown = false;
      let previousPointer = { x: 0, y: 0 };
      let lastTime = performance.now();

      function setAutoRotate(enabled) {
        autoRotate = enabled;
        const button = document.getElementById("autoToggle");
        button.setAttribute("aria-pressed", String(autoRotate));
        button.classList.toggle("auto-on", autoRotate);
        button.textContent = autoRotate ? "Auto-rotate on" : "Auto-rotate off";
      }
      setAutoRotate(autoRotate);

      function updateReadout() {
        let degrees = Math.round(((orientation.yaw * 180 / Math.PI) % 360 + 360) % 360);
        document.getElementById("rotationReadout").textContent =
          `Rotation ${String(degrees).padStart(3, "0")}°`;
      }

      function animateTo(yaw, pitch) {
        setAutoRotate(false);
        const delta = Math.atan2(
          Math.sin(yaw - orientation.yaw),
          Math.cos(yaw - orientation.yaw)
        );
        orientation.targetYaw = orientation.yaw + delta;
        orientation.targetPitch = Math.max(-1.25, Math.min(1.25, pitch));
        orientation.animating = true;
      }

      document.querySelectorAll(".view-button").forEach((button) => {
        button.addEventListener("click", () => {
          const views = {
            front: [0, 0],
            right: [Math.PI / 2, 0],
            back: [Math.PI, 0],
            left: [-Math.PI / 2, 0],
            top: [orientation.yaw, 1.2]
          };
          document.querySelectorAll(".view-button").forEach((item) => item.classList.remove("active"));
          button.classList.add("active");
          animateTo(...views[button.dataset.view]);
        });
      });

      document.querySelectorAll(".finish").forEach((button) => {
        button.addEventListener("click", () => {
          const option = finishOptions[button.dataset.finish];
          metalMaterial.color.set(option.frame);
          buttonMaterial.color.set(option.frame);
          backMaterial.color.set(option.back);
          document.getElementById("finishName").textContent = option.name;
          document.querySelectorAll(".finish").forEach((item) => {
            item.setAttribute("aria-pressed", String(item === button));
          });
        });
      });

      document.getElementById("autoToggle").addEventListener("click", () => {
        setAutoRotate(!autoRotate);
      });
      document.getElementById("zoomIn").addEventListener("click", () => {
        zoom = Math.max(4.5, zoom - 0.45);
      });
      document.getElementById("zoomOut").addEventListener("click", () => {
        zoom = Math.min(9, zoom + 0.45);
      });

      canvas.addEventListener("pointerdown", (event) => {
        pointerDown = true;
        previousPointer = { x: event.clientX, y: event.clientY };
        orientation.animating = false;
        setAutoRotate(false);
        canvas.classList.add("dragging");
        canvas.setPointerCapture(event.pointerId);
      });
      canvas.addEventListener("pointermove", (event) => {
        if (!pointerDown) return;
        const deltaX = event.clientX - previousPointer.x;
        const deltaY = event.clientY - previousPointer.y;
        previousPointer = { x: event.clientX, y: event.clientY };
        orientation.yaw += deltaX * 0.009;
        orientation.pitch = Math.max(-1.25, Math.min(1.25, orientation.pitch + deltaY * 0.008));
        orientation.targetYaw = orientation.yaw;
        orientation.targetPitch = orientation.pitch;
        updateReadout();
      });
      function endDrag() {
        pointerDown = false;
        canvas.classList.remove("dragging");
      }
      canvas.addEventListener("pointerup", endDrag);
      canvas.addEventListener("pointercancel", endDrag);
      canvas.addEventListener("wheel", (event) => {
        event.preventDefault();
        zoom = Math.max(4.5, Math.min(9, zoom + Math.sign(event.deltaY) * 0.35));
      }, { passive: false });

      function resize() {
        const width = canvas.clientWidth;
        const height = canvas.clientHeight;
        if (!width || !height) return;
        renderer.setSize(width, height, false);
        camera.aspect = width / height;
        camera.updateProjectionMatrix();
      }
      window.addEventListener("resize", resize);
      resize();

      function render(now) {
        const delta = Math.min((now - lastTime) / 1000, 0.05);
        lastTime = now;
        if (orientation.animating) {
          const ease = 1 - Math.exp(-5.5 * delta);
          orientation.yaw += (orientation.targetYaw - orientation.yaw) * ease;
          orientation.pitch += (orientation.targetPitch - orientation.pitch) * ease;
          if (Math.abs(orientation.targetYaw - orientation.yaw) < 0.001 &&
              Math.abs(orientation.targetPitch - orientation.pitch) < 0.001) {
            orientation.yaw = orientation.targetYaw;
            orientation.pitch = orientation.targetPitch;
            orientation.animating = false;
          }
        } else if (autoRotate && !pointerDown) {
          orientation.yaw += delta * 0.22;
        }
        phone.rotation.set(orientation.pitch, orientation.yaw, -0.045);
        camera.position.z += (zoom - camera.position.z) * Math.min(1, delta * 7);
        camera.lookAt(0, 0, 0);
        updateReadout();
        renderer.render(scene, camera);
        requestAnimationFrame(render);
      }
      requestAnimationFrame(render);
    })();
  </script>
</body>
</html>
"""


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="📱", layout="wide")
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap');
        .stApp {
            background: #0b1118;
            color: #edf2f7;
            font-family: "Figtree", sans-serif;
        }
        [data-testid="stHeader"] { background: transparent; }
        .block-container {
            max-width: 1440px;
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
        }
        h1, h2, h3, p, label { font-family: "Figtree", sans-serif; }
        h1 { color: #f5f7fa; letter-spacing: -.035em; }
        [data-testid="stTabs"] [role="tablist"] {
            gap: 1.2rem;
            border-bottom: 1px solid rgba(190,205,222,.14);
        }
        [data-testid="stTabs"] [role="tab"] {
            color: #aeb9c6;
            font-weight: 500;
        }
        [data-testid="stTabs"] [aria-selected="true"] {
            color: #eaf1f8;
        }
        [data-testid="stTable"] {
            border: 1px solid rgba(190,205,222,.14);
            border-radius: 12px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title(APP_TITLE)
    st.caption("An interactive product study of smartphone design, materials, display, and camera systems.")

    components.html(VIEWER_HTML, height=660, scrolling=False)

    overview_tab, specifications_tab, display_tab = st.tabs(
        ["Overview", "Specifications", "Display and camera"]
    )
    with overview_tab:
        st.subheader("Designed for everyday use")
        st.write(
            "Explore a conceptual smartphone from every angle. The interactive model highlights "
            "the metal frame, glass back, camera system, side controls, and a sample display."
        )
    with specifications_tab:
        st.subheader("Sample specifications")
        st.table(
            {
                "Specification": [
                    "Display",
                    "Resolution",
                    "Frame",
                    "Rear cameras",
                    "Connectivity",
                    "Battery",
                ],
                "Sample value": [
                    "6.7-inch OLED",
                    "1200 × 2600 pixels",
                    "Aluminium alloy",
                    "Triple-lens system",
                    "5G, Wi-Fi 6, Bluetooth 5.3",
                    "5000 mAh",
                ],
            }
        )
        st.caption("Values are illustrative examples, not specifications for a specific commercial device.")
    with display_tab:
        st.subheader("Display and camera")
        st.write(
            "The sample OLED display uses a high-contrast canvas texture with a restrained ambient "
            "wallpaper. On the back, three rendered lens elements demonstrate a multi-camera layout. "
            "These visual details are conceptual and do not represent measured optical performance."
        )


if __name__ == "__main__":
    main()
