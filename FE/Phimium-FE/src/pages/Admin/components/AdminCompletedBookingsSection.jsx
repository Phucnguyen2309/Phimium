import { useState } from 'react'

import { useLanguage } from '@/context/languageContext.js'
import { formatDateTime, formatDDMMYYYY, formatMoney, matchSearchText } from '@/utils/format.js'

import { AdminBookingDetailModal } from './AdminBookingDetailModal.jsx'
import { AdminCompletionRateCard } from './AdminCompletionRateCard.jsx'
import { AdminPagination } from './AdminPagination.jsx'

function StatTile({ label, value }) {
  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs">
      <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">{label}</p>
      <p className="mt-3 text-2xl font-black tracking-tight text-blue-950">{value}</p>
    </div>
  )
}

export function AdminCompletedBookingsSection({
  bookings = [],
  completionStats = null,
  loading = false,
  error = null,
  pagination = { page: 0, size: 10, totalPages: 1, totalElements: 0 },
  onPageChange,
  onSizeChange,
}) {
  const { t } = useLanguage()
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedBookingId, setSelectedBookingId] = useState(null)

  const keyword = searchTerm.trim()
  const filteredBookings = keyword
    ? bookings.filter(
        (b) =>
          matchSearchText(b.invoiceCode, keyword) ||
          matchSearchText(b.customerName, keyword) ||
          matchSearchText(b.customerEmail, keyword) ||
          matchSearchText(b.activityTitle, keyword) ||
          matchSearchText(b.buddyName, keyword),
      )
    : bookings

  return (
    <div className="space-y-4">
      {/* 1. Tỉ lệ hoàn thành + số liệu */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <AdminCompletionRateCard stats={completionStats} loading={loading} />
        <StatTile
          label={t('admin.completed.completedCount')}
          value={completionStats ? completionStats.completed : '—'}
        />
        <StatTile
          label={t('admin.completed.totalCount')}
          value={completionStats ? completionStats.total : '—'}
        />
      </div>

      {/* 2. Tìm kiếm trong trang hiện tại */}
      <div className="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-sm">
        <div className="relative max-w-sm">
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder={t('admin.completed.searchPlaceholder')}
            className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 pl-9 pr-8 text-xs text-slate-900 outline-none transition focus:border-emerald-600 focus:ring-1 focus:ring-emerald-600"
          />
          <svg
            className="absolute left-3 top-2.5 h-4 w-4 text-slate-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth="2"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z"
            />
          </svg>
          {searchTerm && (
            <button
              type="button"
              onClick={() => setSearchTerm('')}
              aria-label={t('admin.completed.clearSearch')}
              className="absolute right-2.5 top-2.5 text-slate-400 hover:text-slate-600"
            >
              ✕
            </button>
          )}
        </div>
      </div>

      {/* 3. Bảng đơn đã hoàn thành */}
      {loading ? (
        <div className="flex h-64 items-center justify-center rounded-2xl border border-slate-200/80 bg-white text-sm text-slate-400">
          <div className="flex items-center gap-2">
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-emerald-600 border-t-transparent" />
            <span>{t('admin.common.loading')}</span>
          </div>
        </div>
      ) : error ? (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-6 text-sm font-semibold text-red-600">
          {t('admin.completed.loadError')}
        </div>
      ) : bookings.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-emerald-200 bg-emerald-50/50 p-12 text-center">
          <p className="font-bold text-blue-950">{t('admin.completed.emptyTitle')}</p>
          <p className="mt-1 text-xs text-slate-500">{t('admin.completed.emptyDesc')}</p>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-200/80 bg-white shadow-xs">
          {filteredBookings.length === 0 ? (
            <p className="p-8 text-center text-xs text-slate-500">{t('admin.completed.noMatch')}</p>
          ) : (
            <table className="w-full min-w-[820px] table-fixed text-left text-sm text-slate-600">
              <colgroup>
                <col className="w-[22%]" />
                <col className="w-[24%]" />
                <col className="w-[13%]" />
                <col className="w-[14%]" />
                <col className="w-[14%]" />
                <col className="w-[13%]" />
              </colgroup>
              <thead className="border-b border-slate-200 bg-slate-50 text-xs font-bold text-blue-950">
                <tr>
                  <th className="px-4 py-3.5">{t('admin.completed.thBooking')}</th>
                  <th className="px-4 py-3.5">{t('admin.completed.thTour')}</th>
                  <th className="px-4 py-3.5">{t('admin.completed.thGuests')}</th>
                  <th className="px-4 py-3.5">{t('admin.completed.thBuddy')}</th>
                  <th className="px-4 py-3.5">{t('admin.completed.thCheckIn')}</th>
                  <th className="px-4 py-3.5 text-right">{t('admin.completed.thTotal')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100/80">
                {filteredBookings.map((b) => (
                  <tr
                    key={b.id}
                    onClick={() => setSelectedBookingId(b.id)}
                    className="group cursor-pointer transition hover:bg-emerald-50/40"
                  >
                    <td className="px-4 py-3.5 align-middle">
                      <p className="truncate font-mono text-xs font-bold text-blue-950">{b.invoiceCode}</p>
                      <p className="mt-0.5 truncate font-semibold text-slate-900" title={b.customerName}>
                        {b.customerName}
                      </p>
                      {b.customerEmail && (
                        <p className="truncate text-xs text-slate-400">{b.customerEmail}</p>
                      )}
                    </td>
                    <td className="px-4 py-3.5 align-middle">
                      <p
                        className="truncate font-semibold text-blue-950 transition group-hover:text-emerald-700"
                        title={b.activityTitle}
                      >
                        {b.activityTitle}
                      </p>
                      <p className="mt-0.5 truncate text-xs text-slate-400">
                        {formatDDMMYYYY(b.departureDate)}
                        {b.startTime ? ` · ${b.startTime}` : ''}
                      </p>
                    </td>
                    <td className="px-4 py-3.5 align-middle text-xs">
                      {t('admin.completed.guests', { adults: b.adultCount, children: b.childCount })}
                    </td>
                    <td className="px-4 py-3.5 align-middle">
                      {b.buddyName ? (
                        <span
                          className="inline-flex max-w-full items-center truncate rounded-lg border border-indigo-100/80 bg-indigo-50 px-2.5 py-0.5 text-xs font-semibold text-indigo-700"
                          title={b.buddyName}
                        >
                          <span className="truncate">{b.buddyName}</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center rounded-lg bg-slate-100 px-2 py-0.5 text-xs italic text-slate-400">
                          {t('admin.completed.unassigned')}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3.5 align-middle text-xs">
                      {b.checkedInAt
                        ? formatDateTime(b.checkedInAt)
                        : t('admin.completed.notCheckedIn')}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3.5 text-right align-middle">
                      <span className="text-sm font-bold text-blue-950">{formatMoney(b.totalAmount)}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          <AdminPagination
            currentPage={pagination.page}
            totalPages={pagination.totalPages}
            totalElements={pagination.totalElements}
            pageSize={pagination.size}
            onPageChange={onPageChange}
            onPageSizeChange={onSizeChange}
          />
        </div>
      )}

      {selectedBookingId && (
        <AdminBookingDetailModal
          isOpen={true}
          bookingId={selectedBookingId}
          onClose={() => setSelectedBookingId(null)}
        />
      )}
    </div>
  )
}
