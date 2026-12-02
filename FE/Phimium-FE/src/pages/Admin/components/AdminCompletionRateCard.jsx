import { useLanguage } from '@/context/languageContext.js'
import { formatPercent } from '@/utils/format.js'

// Thẻ tỉ lệ hoàn thành: COMPLETED / (COMPLETED + CANCELLED) – chỉ tính đơn đã kết thúc
export function AdminCompletionRateCard({
  stats = null,
  loading = false,
  onViewCompleted,
  className = '',
}) {
  const { t } = useLanguage()
  const hasStats = Boolean(stats)
  const rate = hasStats ? Math.min(Math.max(Number(stats.rate) || 0, 0), 100) : 0

  return (
    <div
      className={`flex flex-col justify-between gap-4 rounded-2xl border border-emerald-200/70 bg-emerald-50/40 p-5 ${className}`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-bold text-emerald-900">{t('admin.completion.title')}</p>
          <p className="mt-1 text-2xl font-black text-emerald-950">
            {loading ? t('admin.completion.calculating') : hasStats ? formatPercent(rate) : '—'}
          </p>
        </div>
        {onViewCompleted && (
          <button
            type="button"
            onClick={onViewCompleted}
            className="shrink-0 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-bold text-white shadow-xs transition hover:bg-emerald-700 active:scale-95"
          >
            {t('admin.completion.viewCompleted')}
          </button>
        )}
      </div>

      <div>
        <div
          className="h-2 w-full overflow-hidden rounded-full bg-emerald-100"
          role="progressbar"
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={rate}
          aria-label={t('admin.completion.title')}
        >
          <div
            className="h-full rounded-full bg-emerald-500 transition-[width] duration-500"
            style={{ width: `${rate}%` }}
          />
        </div>
        <p className="mt-2 text-[11px] font-medium text-emerald-800">
          {hasStats
            ? t('admin.completion.detail', {
                completed: stats.completed,
                ended: stats.ended,
                cancelled: stats.cancelled,
              })
            : t('admin.completion.unavailable')}
        </p>
      </div>
    </div>
  )
}
