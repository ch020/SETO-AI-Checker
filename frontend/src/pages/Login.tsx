const Login = () => {
    const loginUrl = import.meta.env.VITE_DISCORD_LOGIN as string
    return (
        <div className="max-w-md mx-auto bg-white p-6 rounded-lg shadow">
            <h1 className="text-xl font-semibold mb-2">Login</h1>
            <p className="text-sm text-gray-600 mb-4">Use your Discord account to sign in.</p>
            <a className="bg-black text-white px-4 py-2 rounded" href={loginUrl}>Login with Discord</a>
        </div>
    )
}
export default Login