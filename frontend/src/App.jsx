import React, { useState, useEffect } from 'react';
import { 
  AlertCircle, Users, FileText, TrendingUp, Clock, Award, Briefcase, 
  ChevronRight, Search, Filter, X, CheckCircle, XCircle, Loader2,
  ChevronDown, ChevronUp, Brain, Database, Settings, List, ExternalLink
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:5000/api';

// Hàm helper để đảm bảo luôn trả về một mảng
const safeArray = (data) => {
  if (!data) return [];
  if (Array.isArray(data)) return data;
  if (typeof data === 'object' && data !== null) return Object.values(data);
  return [];
};

const App = () => {
  const [activeTab, setActiveTab] = useState('details');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [expandedCards, setExpandedCards] = useState({});
  
  const [dbInfo, setDbInfo] = useState(null);
  const [employees, setEmployees] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [employeeSkills, setEmployeeSkills] = useState([]);
  const [taskRequirements, setTaskRequirements] = useState([]);
  const [taskAssignments, setTaskAssignments] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterDept, setFilterDept] = useState('all');
  const [selectedDatabase, setSelectedDatabase] = useState('employees');
  const [databaseFilter, setDatabaseFilter] = useState(null);
  const [filteredData, setFilteredData] = useState(null);
  
  const [taskForm, setTaskForm] = useState({
    title: '',
    description: '',
    domain: 'backend',
    priority: 'medium',
    estimated_hours: 40,
    required_role_level: 'mid',
    complexity_score: 5,
    deadline: '',
    tags: '',
    required_skills: []
  });
  
  const [skillForm, setSkillForm] = useState({
    skill: '',
    required: true,
    importance: 3,
    min_level: 'mid',
    years_experience_required: 2
  });
  
  const [recommendations, setRecommendations] = useState(null);

  // Fetch data khi tab hoặc database selection thay đổi
  useEffect(() => {
    if (activeTab === 'details') {
      fetchDatabaseInfo();
      if (databaseFilter) {
        applyDatabaseFilter();
      } else {
        setFilteredData(null);
      }
    }
  }, [activeTab, selectedDatabase, databaseFilter]);

  const fetchDatabaseInfo = async () => {
    setLoading(true);
    try {
      const [infoRes, empRes, taskRes, skillsRes, reqRes, assignRes] = await Promise.all([
        fetch(`${API_BASE_URL}/info`),
        fetch(`${API_BASE_URL}/employees`),
        fetch(`${API_BASE_URL}/tasks`),
        fetch(`${API_BASE_URL}/employee-skills`),
        fetch(`${API_BASE_URL}/task-requirements`),
        fetch(`${API_BASE_URL}/task-assignments`)
      ]);
      
      const info = await infoRes.json();
      const emp = await empRes.json();
      const task = await taskRes.json();
      const skills = await skillsRes.json();
      const requirements = await reqRes.json();
      const assignments = await assignRes.json();
      
      setDbInfo(info);
      // Đảm bảo luôn set là mảng, kể cả khi API trả về undefined
      setEmployees(safeArray(emp.employees));
      setTasks(safeArray(task.tasks));
      setEmployeeSkills(safeArray(skills.employee_skills));
      setTaskRequirements(safeArray(requirements.task_requirements));
      setTaskAssignments(safeArray(assignments.task_assignments));
    } catch (err) {
      console.error('Fetch error:', err);
      setError('Không thể kết nối tới server. Vui lòng khởi động backend API.');
      // Set mảng rỗng khi có lỗi
      setEmployees([]);
      setTasks([]);
      setEmployeeSkills([]);
      setTaskRequirements([]);
      setTaskAssignments([]);
    } finally {
      setLoading(false);
    }
  };

  const applyDatabaseFilter = async () => {
    if (!databaseFilter) return;
    
    setLoading(true);
    try {
      let response;
      let endpoint = '';
      let body = {};

      switch (databaseFilter.type) {
        case 'employee':
          endpoint = '/employees/filter';
          body = { employee_id: databaseFilter.id };
          break;
        case 'employee_skills':
          endpoint = '/employee-skills/filter';
          body = { employee_id: databaseFilter.employeeId };
          break;
        case 'skill':
          endpoint = '/employee-skills/filter';
          body = { skill_name: databaseFilter.skill };
          break;
        case 'domain':
          endpoint = '/tasks/filter';
          body = { domain: databaseFilter.domain };
          break;
        case 'skill_type':  // THÊM CASE MỚI NÀY
          endpoint = '/employee-skills/filter';
          body = { skill_type: databaseFilter.skill };
          break;
        case 'department':
          endpoint = '/employees/filter';
          body = { department: databaseFilter.department };
          break;
        default:
          return;
      }

      console.log('Sending filter request:', { endpoint, body });

      response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      
      const result = await response.json();
      console.log('Filter response:', result);
      
      if (result.success) {
        setFilteredData(result);
      } else {
        setError(result.error || 'Không thể áp dụng filter');
        setFilteredData(null);
      }
    } catch (err) {
      console.error('Filter error:', err);
      setError('Không thể kết nối tới server để áp dụng filter');
      setFilteredData(null);
    } finally {
      setLoading(false);
    }
  };

  // Hàm xử lý click để kiểm chứng dữ liệu
  const handleDataVerification = (type, data) => {
    setDatabaseFilter({ type, ...data });
    setActiveTab('details');
    
    // Tự động chọn database phù hợp
    switch (type) {
      case 'employee':
        setSelectedDatabase('employees');
        break;
      case 'employee_skills':
      case 'skill':
        setSelectedDatabase('employee-skills');
        break;
      case 'skill_type':  // THÊM CASE NÀY
        setSelectedDatabase('employee-skills');
        break;
      case 'domain':
        setSelectedDatabase('tasks');
        break;
      case 'department':
        setSelectedDatabase('employees');
        break;
      default:
        setSelectedDatabase('employees');
    }
  };

  const clearFilter = () => {
    setDatabaseFilter(null);
    setFilteredData(null);
  };

  // Component cho clickable data
  const ClickableData = ({ children, type, data, className = "" }) => (
    <button
      onClick={() => handleDataVerification(type, data)}
      className={`inline-flex items-center px-2 py-1 rounded-md bg-blue-50 text-blue-700 hover:bg-blue-100 border border-blue-200 transition-colors cursor-pointer ${className}`}
      title={`Click để kiểm chứng trong database: ${type}`}
    >
      <span>{children}</span>
      <ExternalLink className="w-3 h-3 ml-1" />
    </button>
  );

  // Hàm extract skills từ explanation
  const extractSkillsFromExplanation = (explanation) => {
    if (!explanation) return [];
    
    const skillKeywords = ['Java', 'Spring', 'Boot', 'Microservices', 'Python', 'JavaScript', 
                          'React', 'Node.js', 'SQL', 'MongoDB', 'Docker', 'Kubernetes',
                          'AWS', 'Azure', 'GCP', 'Backend', 'Frontend', 'DevOps', 'Payment'];
    
    const foundSkills = [];
    skillKeywords.forEach(skill => {
      if (explanation.includes(skill)) {
        foundSkills.push(skill);
      }
    });
    
    return foundSkills;
  };

  const handleAddSkill = () => {
    if (!skillForm.skill.trim()) return;
    
    setTaskForm(prev => ({
      ...prev,
      required_skills: [...prev.required_skills, { ...skillForm }]
    }));
    
    setSkillForm({
      skill: '',
      required: true,
      importance: 3,
      min_level: 'mid',
      years_experience_required: 2
    });
  };

  const handleRemoveSkill = (index) => {
    setTaskForm(prev => ({
      ...prev,
      required_skills: prev.required_skills.filter((_, i) => i !== index)
    }));
  };

  const handleSubmitTask = async () => {
    if (!taskForm.title || !taskForm.description || !taskForm.deadline) {
      setError('Vui lòng điền đầy đủ thông tin bắt buộc');
      return;
    }
    
    if (taskForm.required_skills.length === 0) {
      setError('Vui lòng thêm ít nhất 1 kỹ năng yêu cầu');
      return;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_BASE_URL}/recommend`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(taskForm)
      });
      
      const result = await response.json();
      
      if (result.success) {
        setRecommendations(result);
        setExpandedCards({});
      } else {
        setError(result.error || 'Có lỗi xảy ra');
      }
    } catch (err) {
      setError('Không thể kết nối tới server. Vui lòng kiểm tra backend API.');
    } finally {
      setLoading(false);
    }
  };

  const toggleCard = (employeeId) => {
    setExpandedCards(prev => ({
      ...prev,
      [employeeId]: !prev[employeeId]
    }));
  };

  const formatExplanation = (explanation) => {
    if (!explanation) return '';
    
    return explanation
      .replace(/(💪|⚠️|💡)/g, '\n\n$1')
      .replace(/\n{3,}/g, '\n\n')
      .replace(/•/g, '\n•')
      .trim();
  };

  const filteredEmployees = safeArray(employees).filter(emp => {
    const matchSearch = emp.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
                       emp.employee_id?.toLowerCase().includes(searchTerm.toLowerCase());
    const matchDept = filterDept === 'all' || emp.department === filterDept;
    return matchSearch && matchDept;
  });

  const departments = [...new Set(safeArray(employees).map(e => e.department).filter(Boolean))];

  // Render table based on selected database
  const renderDatabaseTable = () => {
    let dataToRender = [];

    switch (selectedDatabase) {
      case 'employees':
        dataToRender = filteredData ? safeArray(filteredData.employees) : safeArray(filteredEmployees);
        return (
          <div className="overflow-x-auto">
            {databaseFilter && (
              <div className="mb-4 flex items-center justify-between bg-yellow-50 p-3 rounded-lg">
                <div className="flex items-center space-x-2">
                  <Filter className="w-4 h-4 text-yellow-600" />
                  <span className="text-sm text-yellow-800">
                    Đang filter: {databaseFilter.type} - {databaseFilter.id || databaseFilter.department}
                  </span>
                </div>
                <button
                  onClick={clearFilter}
                  className="text-sm text-yellow-700 hover:text-yellow-900 underline"
                >
                  Xóa filter
                </button>
              </div>
            )}
            
            {dataToRender.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                Không có dữ liệu employees để hiển thị
              </div>
            ) : (
              <table className="w-full">
                <thead className="bg-gray-50 border-b-2 border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">ID</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Name</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Department</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Role Level</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Experience</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Available Hours</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Rating</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dataToRender.map((emp, index) => (
                    <tr key={emp.employee_id || index} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{emp.employee_id}</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{emp.name}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{emp.department}</td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                          Level {emp.role_level}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600">{emp.experience_years} years</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{emp.available_hours}h</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center space-x-1">
                          <Award className="w-4 h-4 text-yellow-500" />
                          <span className="text-sm font-semibold text-gray-900">{emp.avg_rating}</span>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        );

      case 'tasks':
        dataToRender = filteredData ? safeArray(filteredData.tasks) : safeArray(tasks);
        return (
          <div className="overflow-x-auto">
            {databaseFilter && (
              <div className="mb-4 flex items-center justify-between bg-yellow-50 p-3 rounded-lg">
                <div className="flex items-center space-x-2">
                  <Filter className="w-4 h-4 text-yellow-600" />
                  <span className="text-sm text-yellow-800">
                    Đang filter: {databaseFilter.type} - {databaseFilter.domain}
                  </span>
                </div>
                <button
                  onClick={clearFilter}
                  className="text-sm text-yellow-700 hover:text-yellow-900 underline"
                >
                  Xóa filter
                </button>
              </div>
            )}
            
            {dataToRender.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                Không có dữ liệu tasks để hiển thị
              </div>
            ) : (
              <table className="w-full">
                <thead className="bg-gray-50 border-b-2 border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Task ID</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Title</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Domain</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Priority</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Complexity</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Status</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Hours</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dataToRender.map((task, index) => (
                    <tr key={task.task_id || index} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{task.task_id}</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{task.title}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{task.domain}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                          task.priority === 'high' ? 'bg-red-100 text-red-800' :
                          task.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-green-100 text-green-800'
                        }`}>
                          {task.priority}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600">{task.complexity_score}/10</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                          task.status === 'completed' ? 'bg-green-100 text-green-800' :
                          task.status === 'in_progress' ? 'bg-blue-100 text-blue-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {task.status}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600">{task.estimated_hours}h</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        );

      case 'employee-skills':
        // Xử lý nhiều trường hợp có thể có của filteredData
        if (filteredData) {
          if (Array.isArray(filteredData.employee_skills)) {
            dataToRender = filteredData.employee_skills;
          } else if (Array.isArray(filteredData.data)) {
            dataToRender = filteredData.data;
          } else if (Array.isArray(filteredData)) {
            dataToRender = filteredData;
          } else {
            dataToRender = [];
          }
        } else {
          dataToRender = safeArray(employeeSkills);
        }
        
        return (
          <div className="overflow-x-auto">
            {databaseFilter && (
              <div className="mb-4 flex items-center justify-between bg-yellow-50 p-3 rounded-lg">
                <div className="flex items-center space-x-2">
                  <Filter className="w-4 h-4 text-yellow-600" />
                  <span className="text-sm text-yellow-800">
                    Đang filter: {databaseFilter.type} - {databaseFilter.employeeId || databaseFilter.skill}
                  </span>
                </div>
                <button
                  onClick={clearFilter}
                  className="text-sm text-yellow-700 hover:text-yellow-900 underline"
                >
                  Xóa filter
                </button>
              </div>
            )}
            
            {dataToRender.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                Không có dữ liệu skills để hiển thị
              </div>
            ) : (
              <table className="w-full">
                <thead className="bg-gray-50 border-b-2 border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Employee ID</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Skill Name</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Proficiency Level</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Years Experience</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Skill Type</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dataToRender.map((skill, index) => (
                    <tr key={index} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{skill.employee_id}</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{skill.skill_name || skill.skill}</td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-1 text-xs font-semibold rounded-full bg-purple-100 text-purple-800">
                          {skill.proficiency_level || skill.level}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600">{skill.years_experience || skill.years} years</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{skill.skill_type || skill.type}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        );

      case 'task-requirements':
        dataToRender = safeArray(taskRequirements);
        return (
          <div className="overflow-x-auto">
            {dataToRender.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                Không có dữ liệu task requirements để hiển thị
              </div>
            ) : (
              <table className="w-full">
                <thead className="bg-gray-50 border-b-2 border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Task ID</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Skill </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Required</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Importance </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Min Level</th>                
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Years Required</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Note</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dataToRender.map((req, index) => (
                    <tr key={index} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{req.task_id}</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{req.skill}</td>
                      <td className="px-4 py-3">
                        {req.required ? (
                          <CheckCircle className="w-5 h-5 text-green-500" />
                        ) : (
                          <XCircle className="w-5 h-5 text-gray-400" />
                        )}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600">{req.importance}/5</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{req.min_level}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{req.years_experience} years</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{req.optional_notes}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        );

      case 'task-assignments':
        dataToRender = safeArray(taskAssignments);
        return (
          <div className="overflow-x-auto">
            {dataToRender.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                Không có dữ liệu task assignments để hiển thị
              </div>
            ) : (
              <table className="w-full">
                <thead className="bg-gray-50 border-b-2 border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Task ID</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Employee ID</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Relevance Score</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Actual Hours</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Quality Rating</th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Role on Task</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dataToRender.map((assignment, index) => (
                    <tr key={index} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{assignment.task_id}</td>
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{assignment.employee_id}</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{assignment.relevance_score}</td>
                      <td className="px-4 py-3 text-sm text-gray-900">{assignment.actual_hours}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{assignment.quality_rating}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{assignment.role_on_task}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        );

      default:
        return (
          <div className="text-center py-8 text-gray-500">
            Chọn một database để hiển thị dữ liệu
          </div>
        );
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      <header className="bg-white shadow-md border-b-4 border-indigo-500">
        <div className="max-w-7xl mx-auto px-6 py-5">
          <div className="flex items-center space-x-3">
            <div className="bg-indigo-600 p-2 rounded-lg">
              <Briefcase className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Employee Task Recommender</h1>
              <p className="text-sm text-gray-600">AI-Powered Task Assignment System</p>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-6">
        <div className="bg-white rounded-xl shadow-lg p-2 flex space-x-2">
          <button
            onClick={() => setActiveTab('details')}
            className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all duration-200 flex items-center justify-center space-x-2 ${
              activeTab === 'details'
                ? 'bg-indigo-600 text-white shadow-md'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            <Database className="w-5 h-5" />
            <span>Database Details</span>
          </button>
          <button
            onClick={() => setActiveTab('recommend')}
            className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all duration-200 flex items-center justify-center space-x-2 ${
              activeTab === 'recommend'
                ? 'bg-indigo-600 text-white shadow-md'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            <TrendingUp className="w-5 h-5" />
            <span>Employee Recommendation</span>
          </button>
        </div>
      </div>

      {error && (
        <div className="max-w-7xl mx-auto px-6 mb-4">
          <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-lg flex items-start space-x-3">
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-red-800 font-semibold">Lỗi</p>
              <p className="text-red-700 text-sm">{error}</p>
            </div>
            <button onClick={() => setError(null)} className="ml-auto">
              <X className="w-5 h-5 text-red-600" />
            </button>
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-6 pb-12">
        {activeTab === 'details' && (
          <div className="space-y-6">
            {dbInfo && (
              <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
                <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-blue-500">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-gray-600 text-sm">Total Employees</p>
                      <p className="text-3xl font-bold text-gray-900">{dbInfo.total_employees}</p>
                    </div>
                    <Users className="w-10 h-10 text-blue-500" />
                  </div>
                </div>
                <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-green-500">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-gray-600 text-sm">Total Tasks</p>
                      <p className="text-3xl font-bold text-gray-900">{dbInfo.total_tasks}</p>
                    </div>
                    <FileText className="w-10 h-10 text-green-500" />
                  </div>
                </div>
                <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-purple-500">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-gray-600 text-sm">Employee Skills</p>
                      <p className="text-3xl font-bold text-gray-900">{dbInfo.total_skills}</p>
                    </div>
                    <Award className="w-10 h-10 text-purple-500" />
                  </div>
                </div>
                <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-orange-500">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-gray-600 text-sm">Task Assignments</p>
                      <p className="text-3xl font-bold text-gray-900">{dbInfo.total_assignments}</p>
                    </div>
                    <Briefcase className="w-10 h-10 text-orange-500" />
                  </div>
                </div>
                <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-red-500">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-gray-600 text-sm">Task Requirements</p>
                      <p className="text-3xl font-bold text-gray-900">{dbInfo.total_requirements}</p>
                    </div>
                    <List className="w-10 h-10 text-red-500" />
                  </div>
                </div>
              </div>
            )}

            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-bold text-gray-900">Database Explorer</h2>
                <div className="flex space-x-3">
                  <select
                    value={selectedDatabase}
                    onChange={(e) => setSelectedDatabase(e.target.value)}
                    className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  >
                    <option value="employees">Employees Database</option>
                    <option value="tasks">Tasks Database</option>
                    <option value="employee-skills">Employee Skills</option>
                    <option value="task-requirements">Task Requirements</option>
                    <option value="task-assignments">Task Assignments</option>
                  </select>
                  
                  {selectedDatabase === 'employees' && (
                    <>
                      <div className="relative">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                        <input
                          type="text"
                          placeholder="Search employees..."
                          value={searchTerm}
                          onChange={(e) => setSearchTerm(e.target.value)}
                          className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                        />
                      </div>
                      <select
                        value={filterDept}
                        onChange={(e) => setFilterDept(e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                      >
                        <option value="all">All Departments</option>
                        {departments.map(dept => (
                          <option key={dept} value={dept}>{dept}</option>
                        ))}
                      </select>
                    </>
                  )}
                </div>
              </div>
              
              {renderDatabaseTable()}
            </div>
          </div>
        )}

        {activeTab === 'recommend' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Phần tạo task */}
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Create New Task</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Task Title *</label>
                  <input
                    type="text"
                    value={taskForm.title}
                    onChange={(e) => setTaskForm({...taskForm, title: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    placeholder="e.g., Payment System Microservice"
                  />
                </div>

                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Description *</label>
                  <textarea
                    value={taskForm.description}
                    onChange={(e) => setTaskForm({...taskForm, description: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    rows="3"
                    placeholder="Describe the task requirements..."
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Domain *</label>
                    <select
                      value={taskForm.domain}
                      onChange={(e) => setTaskForm({...taskForm, domain: e.target.value})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    >
                      <option value="backend">Backend</option>
                      <option value="frontend">Frontend</option>
                      <option value="fullstack">Fullstack</option>
                      <option value="devops">DevOps</option>
                      <option value="data">Data</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Priority *</label>
                    <select
                      value={taskForm.priority}
                      onChange={(e) => setTaskForm({...taskForm, priority: e.target.value})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    >
                      <option value="low">Low</option>
                      <option value="medium">Medium</option>
                      <option value="high">High</option>
                      <option value="critical">Critical</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Estimated Hours *</label>
                    <input
                      type="number"
                      min="1"
                      value={taskForm.estimated_hours}
                      onChange={(e) => setTaskForm({...taskForm, estimated_hours: parseInt(e.target.value) || 0})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Complexity (1-10) *</label>
                    <input
                      type="number"
                      min="1"
                      max="10"
                      value={taskForm.complexity_score}
                      onChange={(e) => setTaskForm({...taskForm, complexity_score: parseInt(e.target.value) || 5})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Role Level *</label>
                    <select
                      value={taskForm.required_role_level}
                      onChange={(e) => setTaskForm({...taskForm, required_role_level: e.target.value})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    >
                      <option value="junior">Junior</option>
                      <option value="mid">Mid</option>
                      <option value="senior">Senior</option>
                      <option value="lead">Lead</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Deadline *</label>
                    <input
                      type="date"
                      value={taskForm.deadline}
                      onChange={(e) => setTaskForm({...taskForm, deadline: e.target.value})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Tags (comma-separated)</label>
                  <input
                    type="text"
                    value={taskForm.tags}
                    onChange={(e) => setTaskForm({...taskForm, tags: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                    placeholder="e.g., microservices,payment,backend"
                  />
                </div>

                <div className="border-t pt-4">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Required Skills</h3>
                  
                  <div className="space-y-3 mb-4">
                    <div className="grid grid-cols-2 gap-3">
                      <input
                        type="text"
                        value={skillForm.skill}
                        onChange={(e) => setSkillForm({...skillForm, skill: e.target.value})}
                        className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
                        placeholder="Skill name (e.g., Java)"
                      />
                      <select
                        value={skillForm.min_level}
                        onChange={(e) => setSkillForm({...skillForm, min_level: e.target.value})}
                        className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
                      >
                        <option value="junior">Junior</option>
                        <option value="mid">Mid</option>
                        <option value="senior">Senior</option>
                        <option value="expert">Expert</option>
                      </select>
                    </div>
                    <div className="grid grid-cols-3 gap-3">
                      <div>
                        <label className="text-xs text-gray-600">Importance (1-5)</label>
                        <input
                          type="number"
                          min="1"
                          max="5"
                          value={skillForm.importance}
                          onChange={(e) => setSkillForm({...skillForm, importance: parseInt(e.target.value) || 3})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
                        />
                      </div>
                      <div>
                        <label className="text-xs text-gray-600">Years Required</label>
                        <input
                          type="number"
                          min="0"
                          value={skillForm.years_experience_required}
                          onChange={(e) => setSkillForm({...skillForm, years_experience_required: parseInt(e.target.value) || 0})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
                        />
                      </div>
                      <div className="flex items-end">
                        <button
                          type="button"
                          onClick={handleAddSkill}
                          className="w-full px-3 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 text-sm font-semibold"
                        >
                          Add Skill
                        </button>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-2">
                    {taskForm.required_skills.map((skill, idx) => (
                      <div key={idx} className="flex items-center justify-between bg-gray-50 p-3 rounded-lg">
                        <div className="flex-1">
                          <span className="font-semibold text-gray-900">{skill.skill}</span>
                          <span className="text-sm text-gray-600 ml-3">
                            Level: {skill.min_level} | Importance: {skill.importance}/5 | {skill.years_experience_required} years
                          </span>
                        </div>
                        <button
                          type="button"
                          onClick={() => handleRemoveSkill(idx)}
                          className="text-red-600 hover:text-red-800"
                        >
                          <X className="w-5 h-5" />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>

                <button
                  onClick={handleSubmitTask}
                  disabled={loading}
                  className="w-full py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg font-semibold hover:from-indigo-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      <span>Processing...</span>
                    </>
                  ) : (
                    <>
                      <TrendingUp className="w-5 h-5" />
                      <span>Get Recommendations</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Phần hiển thị recommendations với tính năng click để kiểm chứng */}
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Top Recommendations</h2>
              
              {!recommendations ? (
                <div className="text-center py-12">
                  <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                  <p className="text-gray-500">Fill out the form and click "Get Recommendations" to see results</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {safeArray(recommendations.recommendations).map((rec) => {
                    const skillsFromExplanation = extractSkillsFromExplanation(rec.explanation);
                    
                    return (
                      <div 
                        key={rec.employee_id} 
                        className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                      >
                        {/* Header với thông tin cơ bản - CÓ THỂ CLICK */}
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-3">
                            <div className="bg-indigo-100 text-indigo-800 rounded-full w-8 h-8 flex items-center justify-center font-bold">
                              {rec.rank}
                            </div>
                            <div>
                              <ClickableData 
                                type="employee" 
                                data={{ id: rec.employee_id }}
                                className="text-lg font-bold hover:text-indigo-700"
                              >
                                {rec.employee_name}
                              </ClickableData>
                              <p className="text-sm text-gray-600 mt-1">
                                <ClickableData 
                                  type="employee" 
                                  data={{ id: rec.employee_id }}
                                >
                                  {rec.employee_id}
                                </ClickableData>
                                {' • '}
                                <ClickableData 
                                  type="department" 
                                  data={{ department: rec.department }}
                                >
                                  {rec.department}
                                </ClickableData>
                              </p>
                            </div>
                          </div>
                          <div className="flex items-center space-x-4">
                            <div className="text-right">
                              <div className="text-xl font-bold text-indigo-700">
                                {rec.predicted_relevance?.toFixed(2)}
                              </div>
                              <p className="text-xs text-gray-600">Relevance Score</p>
                            </div>
                            <button 
                              onClick={() => toggleCard(rec.employee_id)}
                              className="flex items-center space-x-1 px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
                            >
                              <span className="text-sm font-medium text-gray-700">
                                {expandedCards[rec.employee_id] ? 'Ẩn chi tiết' : 'Chi tiết'}
                              </span>
                              {expandedCards[rec.employee_id] ? (
                                <ChevronUp className="w-4 h-4 text-gray-600" />
                              ) : (
                                <ChevronDown className="w-4 h-4 text-gray-600" />
                              )}
                            </button>
                          </div>
                        </div>

                        {/* Thông tin cơ bản - CÓ THỂ CLICK */}
                        <div className="grid grid-cols-3 gap-4 mt-3 text-sm">
                          <div className="flex flex-col">
                            <span className="text-gray-600">Level</span>
                            <ClickableData 
                              type="employee" 
                              data={{ id: rec.employee_id }}
                              className="font-semibold"
                            >
                              {rec.role_level}
                            </ClickableData>
                          </div>
                          <div className="flex flex-col">
                            <span className="text-gray-600">Experience</span>
                            <span className="font-semibold text-gray-900">{rec.experience_years} years</span>
                          </div>
                          <div className="flex flex-col">
                            <span className="text-gray-600">Rating</span>
                            <span className="font-semibold text-gray-900">{rec.avg_rating}/5</span>
                          </div>
                        </div>

                        {/* Phần chi tiết - chỉ hiển thị khi bấm nút "Chi tiết" */}
                        {expandedCards[rec.employee_id] && (
                          <div className="mt-4 pt-4 border-t border-gray-200 animate-fadeIn">
                            {/* Thông tin bổ sung */}
                            <div className="grid grid-cols-2 gap-4 mb-4">
                              <div className="bg-blue-50 p-3 rounded-lg">
                                <div className="flex items-center space-x-2 mb-1">
                                  <Clock className="w-4 h-4 text-blue-600" />
                                  <span className="text-sm font-medium text-blue-800">Available Hours</span>
                                </div>
                                <p className="text-lg font-bold text-blue-900">{rec.available_hours}h/week</p>
                              </div>
                              <ClickableData 
                                type="employee_skills" 
                                data={{ employeeId: rec.employee_id }}
                                className="bg-green-50 p-3 rounded-lg w-full text-left hover:bg-green-100 transition-colors"
                              >
                                <div className="flex items-center space-x-2 mb-1">
                                  <Award className="w-4 h-4 text-green-600" />
                                  <span className="text-sm font-medium text-green-800">View Skills</span>
                                </div>
                                <p className="text-lg font-bold text-green-900">Click to verify</p>
                              </ClickableData>
                            </div>

                            {/* AI Explanation với skills có thể click */}
                            {rec.explanation && (
                              <div className="bg-purple-50 border border-purple-100 rounded-lg p-4">
                                <div className="flex items-center mb-3">
                                  <Brain className="w-5 h-5 text-purple-600 mr-2" />
                                  <h4 className="font-semibold text-purple-800">AI Analysis</h4>
                                </div>
                                <div className="text-sm text-gray-700 whitespace-pre-line leading-relaxed">
                                  {formatExplanation(rec.explanation)}
                                </div>
                                
                                {/* Hiển thị các skills tìm thấy */}
                                {skillsFromExplanation.length > 0 && (
                                  <div className="mt-3 pt-3 border-t border-purple-200">
                                    <p className="text-xs text-purple-600 mb-2">Skills detected (click to verify):</p>
                                    <div className="flex flex-wrap gap-1">
                                      {skillsFromExplanation.map((skill, index) => (
                                        <ClickableData
                                          key={index}
                                          type="skill_type"
                                          data={{ skill: skill }}
                                          className="text-xs"
                                        >
                                          {skill}
                                        </ClickableData>
                                      ))}
                                    </div>
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      <style jsx>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(-10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
        
        .animate-fadeIn {
          animation: fadeIn 0.3s ease-out;
        }
      `}</style>
    </div>
  );
};

export default App;