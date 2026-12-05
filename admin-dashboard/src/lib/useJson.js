import { useEffect, useState } from "react";
import { fetchJson } from "./data";

// status: "loading" | "ready" | "error"
export function useJson(name) {
  const [state, setState] = useState({ status: "loading", data: null, error: null });
  useEffect(() => {
    let alive = true;
    fetchJson(name)
      .then((data) => alive && setState({ status: "ready", data, error: null }))
      .catch((error) => alive && setState({ status: "error", data: null, error }));
    return () => {
      alive = false;
    };
  }, [name]);
  return state;
}
