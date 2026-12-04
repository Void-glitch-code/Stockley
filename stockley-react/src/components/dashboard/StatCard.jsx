export default function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
}) {
  return (
    <article className="stat-card">
      <div className="stat-card-top">
        <span>{title}</span>

        <div className="stat-card-icon">
          <Icon size={19} />
        </div>
      </div>

      <div className="stat-card-value">{value}</div>

      <div className="stat-card-subtitle">{subtitle}</div>
    </article>
  );
}