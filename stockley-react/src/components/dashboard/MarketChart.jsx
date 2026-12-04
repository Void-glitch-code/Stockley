import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

export default function MarketChart({ data = [] }) {
  if (!data.length) {
    return (
      <div className="chart-empty">
        <div className="chart-empty-icon">↗</div>
        <h3>Market data awaits</h3>
        <p>
          Historical market prices will appear here
          after connecting to Stockley's API.
        </p>
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={290}>
      <LineChart data={data}>
        <CartesianGrid
          stroke="#292c34"
          strokeDasharray="4 4"
          vertical={false}
        />

        <XAxis
          dataKey="date"
          stroke="#858995"
          tickLine={false}
          axisLine={false}
        />

        <YAxis
          stroke="#858995"
          tickLine={false}
          axisLine={false}
          domain={["auto", "auto"]}
        />

        <Tooltip
          contentStyle={{
            background: "#191b21",
            border: "1px solid #353943",
            borderRadius: "8px",
            color: "#fff",
          }}
        />

        <Line
          type="monotone"
          dataKey="close"
          stroke="#f2c64b"
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 5 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}