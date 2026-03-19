import { TransformWrapper, TransformComponent, useControls } from "react-zoom-pan-pinch";

interface Props {
  imgSrc: string;
}

function Controls() {
  const { zoomIn, zoomOut, centerView } = useControls();
  return (
    <div className="absolute top-2 right-2 z-10 flex gap-1">
      <button
        onClick={() => zoomIn()}
        className="bg-white/90 hover:bg-white text-gray-700 w-8 h-8 rounded shadow text-lg font-bold"
      >
        +
      </button>
      <button
        onClick={() => zoomOut()}
        className="bg-white/90 hover:bg-white text-gray-700 w-8 h-8 rounded shadow text-lg font-bold"
      >
        -
      </button>
      <button
        onClick={() => centerView(1.45)}
        className="bg-white/90 hover:bg-white text-gray-700 px-2 h-8 rounded shadow text-xs font-medium"
      >
        Reset
      </button>
    </div>
  );
}

export function ImagePanel({ imgSrc }: Props) {
  return (
    <div className="h-full bg-gray-800 relative">
      <TransformWrapper
        initialScale={1.45}
        minScale={0.5}
        maxScale={5}
        centerOnInit
        centerZoomedOut
      >
        <Controls />
        <TransformComponent
          wrapperStyle={{ width: "100%", height: "100%" }}
          contentStyle={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center" }}
        >
          <img
            src={imgSrc}
            alt="Tarjeta escaneada"
            className="h-full object-contain"
          />
        </TransformComponent>
      </TransformWrapper>
    </div>
  );
}
