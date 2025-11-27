const DEFAULT_BASE = "http://localhost:8000";
const apiRoot = (import.meta.env.VITE_API_URL || DEFAULT_BASE).replace(
  /\/$/,
  ""
);

async function request(path, init = {}) {
  const finalRequest = {
    headers: {
      "Content-Type": "application/json",
      ...(init.headers || {}),
    },
    ...init,
  };

  try {
    const res = await fetch(`${apiRoot}${path}`, finalRequest);
    const parsed = await res.json().catch(() => ({}));

    if (!res.ok) {
      const detail = parsed?.detail || "Something went wrong";
      throw Array.isArray(detail)
        ? new Error(detail.join(", "))
        : new Error(detail);
    }

    return parsed;
  } catch (error) {
    throw new Error(error.message || "Unable to reach the coffee machine");
  }
}

export const api = {
  status: () => request("/status"),
  brew: (type) => request(`/brew/${type}`, { method: "POST" }),
  fillWater: (amount) =>
    request("/fill/water", {
      method: "POST",
      body: JSON.stringify({ amount_ml: amount }),
    }),
  fillCoffee: (amount) =>
    request("/fill/coffee", {
      method: "POST",
      body: JSON.stringify({ amount_g: amount }),
    }),
};
