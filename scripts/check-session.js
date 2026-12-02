// Sample data standing in for the API response.
const logs = [{ postID: 41, minutesLogged: 25 }];

const saved = logs.some(log => log.postID === 42 && log.minutesLogged === 25);
console.log(saved ? "Found the expected session" : "Missing the expected session");
process.exitCode = saved ? 0 : 1;
