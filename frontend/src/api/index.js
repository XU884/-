import request from './request'

// ==================== 认证 ====================
export const login = data => request.post('/auth/login', data)
export const getMe = () => request.get('/auth/me')
export const changePassword = data => request.put('/auth/password', data)

// ==================== 公共数据 ====================
export const getSemesters = () => request.get('/common/semesters')
export const getColleges = () => request.get('/common/colleges')
export const getMajors = collegeId => request.get('/common/majors', { params: { collegeId } })
export const getClasses = majorId => request.get('/common/classes', { params: { majorId } })
export const getCourses = collegeId => request.get('/common/courses', { params: { collegeId } })
export const getTeachers = () => request.get('/common/teachers')

// ==================== 管理员 ====================
export const getStats = () => request.get('/admin/stats')
export const getUserPage = params => request.get('/admin/users', { params })
export const createUser = data => request.post('/admin/users', data)
export const updateUser = (id, data) => request.put(`/admin/users/${id}`, data)
export const deleteUser = id => request.delete(`/admin/users/${id}`)
export const resetPassword = id => request.post(`/admin/users/${id}/reset-password`)
export const setUserEnabled = (id, enabled) => request.put(`/admin/users/${id}/enabled`, { enabled })

export const listColleges = () => request.get('/admin/colleges')
export const createCollege = data => request.post('/admin/colleges', data)
export const updateCollege = (id, data) => request.put(`/admin/colleges/${id}`, data)
export const deleteCollege = id => request.delete(`/admin/colleges/${id}`)

export const listMajors = () => request.get('/admin/majors')
export const createMajor = data => request.post('/admin/majors', data)
export const updateMajor = (id, data) => request.put(`/admin/majors/${id}`, data)
export const deleteMajor = id => request.delete(`/admin/majors/${id}`)

export const listClasses = () => request.get('/admin/classes')
export const createClazz = data => request.post('/admin/classes', data)
export const updateClazz = (id, data) => request.put(`/admin/classes/${id}`, data)
export const deleteClazz = id => request.delete(`/admin/classes/${id}`)

export const listCoursesAdmin = () => request.get('/admin/courses')
export const createCourse = data => request.post('/admin/courses', data)
export const updateCourse = (id, data) => request.put(`/admin/courses/${id}`, data)
export const deleteCourse = id => request.delete(`/admin/courses/${id}`)

export const listSemestersAdmin = () => request.get('/admin/semesters')
export const createSemester = data => request.post('/admin/semesters', data)
export const updateSemester = (id, data) => request.put(`/admin/semesters/${id}`, data)
export const deleteSemester = id => request.delete(`/admin/semesters/${id}`)

export const getTeachings = params => request.get('/admin/teachings', { params })
export const createTeaching = data => request.post('/admin/teachings', data)
export const updateTeaching = (id, data) => request.put(`/admin/teachings/${id}`, data)
export const deleteTeaching = id => request.delete(`/admin/teachings/${id}`)

export const getScorePage = params => request.get('/admin/scores', { params })

// ==================== 教师 ====================
export const getMyTeachings = () => request.get('/teacher/teachings')
export const getEntryRows = id => request.get(`/teacher/teachings/${id}/scores`)
export const saveScores = (id, data) => request.put(`/teacher/teachings/${id}/scores`, data)
export const changeTeachingStatus = (id, status) => request.put(`/teacher/teachings/${id}/status`, { status })
export const getTeachingStats = id => request.get(`/teacher/teachings/${id}/stats`)
export const saveMakeupScores = (id, data) => request.put(`/teacher/teachings/${id}/makeup-scores`, data)

// ==================== 学生 ====================
export const getMyScores = semesterId => request.get('/student/scores', { params: { semesterId } })
export const getGpaTrend = () => request.get('/student/gpa')
export const getMySchedule = semesterId => request.get('/student/schedule', { params: { semesterId } })
