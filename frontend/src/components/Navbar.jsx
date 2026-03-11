import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Dumbbell, Users, GitBranch, Activity } from 'lucide-react'

const Navbar = () => {
	const location = useLocation()

	const navItems = [
		{ path: '/dashboard', label: 'Dashboard', icon: Users },
		{ path: '/clustering', label: 'Clustering', icon: GitBranch },
		{ path: '/prediction', label: 'Prediction', icon: Activity },
	]

	return (
		<nav className="bg-white shadow-lg">
			<div className="container mx-auto px-4">
				<div className="flex justify-between items-center h-16">
					<Link to="/" className="flex items-center space-x-2">
						<Dumbbell className="h-8 w-8 text-blue-600" />
						<span className="font-bold text-xl text-gray-800">
              Athlete ML System
            </span>
					</Link>

					<div className="flex space-x-4">
						{navItems.map(({ path, label, icon: Icon }) => (
							<Link
								key={path}
								to={path}
								className={`flex items-center space-x-1 px-3 py-2 rounded-md text-sm font-medium transition-colors
                  ${location.pathname === path
									? 'bg-blue-100 text-blue-700'
									: 'text-gray-600 hover:bg-gray-100'
								}`}
							>
								<Icon className="h-4 w-4" />
								<span>{label}</span>
							</Link>
						))}
					</div>
				</div>
			</div>
		</nav>
	)
}

export default Navbar