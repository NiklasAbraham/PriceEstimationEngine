import QueryInput from '@/components/pricer/QueryInput'
import PipelineStatus from '@/components/pricer/PipelineStatus'
import ProductProfileCard from '@/components/pricer/ProductProfileCard'
import PriceResultCard from '@/components/pricer/PriceResultCard'
import PriceDistributionChart from '@/components/pricer/PriceDistributionChart'
import ForecastChart from '@/components/pricer/ForecastChart'
import SessionHistory from '@/components/pricer/SessionHistory'

export default function PricerPage() {
  return (
    <div className="min-h-screen bg-bg-base">
      <div className="mx-auto max-w-5xl px-4 py-16">
        {/* Hero */}
        <div className="mb-10 text-center">
          <h1 className="text-4xl font-bold tracking-tight text-white">
            Price any device, in real time
          </h1>
          <p className="mt-3 text-gray-400">
            Describe what you have. PEE pulls the live market and returns a credible distribution with a 90-day forecast.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          {/* Main column */}
          <div className="space-y-4 lg:col-span-2">
            <QueryInput />
            <PipelineStatus />
            <ProductProfileCard />
            <PriceResultCard />
            <PriceDistributionChart />
            <ForecastChart />
          </div>

          {/* Sidebar */}
          <div>
            <SessionHistory />
          </div>
        </div>
      </div>
    </div>
  )
}
