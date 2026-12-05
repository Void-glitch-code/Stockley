
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

export default function MarketChart({
  data = [],
  loading = false,
  symbol = "",
}) {
  if (loading) {
    return (
      <div className="chart-empty">
        <div className="chart-empty-icon">↗</div>
        <h3>Loading historical data...</h3>
        <p>Fetching price history for {symbol}.</p>
      </div>
    );
  }

  if (!data.length) {
    return (
      <div className="chart-empty">
        <div className="chart-empty-icon">↗</div>
        <h3>No historical data available</h3>
        <p>
          There are no historical price records available
          for {symbol || "this stock"}.
        </p>
      </div>
    );
  }

  const formatDate = (value) => {
    if (!value) return "";

    return new Date(value).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
    });
  };

  return (
    <ResponsiveContainer width="100%" height={290}>
      <LineChart
        data={data}
        margin={{ top: 10, right: 15, left: 5, bottom: 5 }}
      >
        <CartesianGrid
          stroke="#292c34"
          strokeDasharray="4 4"
          vertical={false}
        />

        <XAxis
          dataKey="date"
          tickFormatter={formatDate}
          stroke="#858995"
          tickLine={false}
          axisLine={false}
          minTickGap={25}
        />

        <YAxis
          stroke="#858995"
          tickLine={false}
          axisLine={false}
          domain={["auto", "auto"]}
          width={65}
          tickFormatter={(value) => `₹${value}`}
        />

        <Tooltip
          labelFormatter={formatDate}
          formatter={(value) => [
            `₹${Number(value).toFixed(2)}`,
            "Closing Price",
          ]}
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
          name="Closing Price"
          stroke="#f2c64b"
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 5 }}
          connectNulls={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
