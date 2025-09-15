// CookLove 웹사이트 메인 JavaScript

// 전역 변수
let currentUser = null;
let favoriteRecipes = [];

// 페이지 로드 완료 시 초기화
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// 앱 초기화
function initializeApp() {
    // 사용자 세션 확인
    checkUserSession();
    
    // 공통 이벤트 리스너 설정
    setupEventListeners();
    
    // 페이지별 초기화
    const currentPage = window.location.pathname;
    switch(currentPage) {
        case '/':
            initHomePage();
            break;
        case '/recipes':
            initRecipesPage();
            break;
        case '/meal-plan':
            initMealPlanPage();
            break;
    }
}

// 공통 이벤트 리스너 설정
function setupEventListeners() {
    // 네비게이션 메뉴 활성화
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
}

// 사용자 세션 확인 및 UI 업데이트
async function checkUserSession() {
    try {
        const response = await fetch('/api/user/session');
        if (response.ok) {
            const user = await response.json();
            if (user.id) {
                updateUIForLoggedInUser(user);
            } else {
                updateUIForLoggedOutUser();
            }
        } else {
            updateUIForLoggedOutUser();
        }
    } catch (error) {
        console.error('세션 확인 실패:', error);
        updateUIForLoggedOutUser();
    }
}

function updateUIForLoggedInUser(user) {
    // 로그인/회원가입 링크 숨기기
    const loginLink = document.getElementById('loginLink');
    const registerLink = document.getElementById('registerLink');
    const userMenu = document.getElementById('userMenu');
    const userNameNav = document.getElementById('userNameNav');
    
    if (loginLink) loginLink.style.display = 'none';
    if (registerLink) registerLink.style.display = 'none';
    if (userMenu) userMenu.style.display = 'block';
    if (userNameNav) userNameNav.textContent = user.email.split('@')[0];
}

function updateUIForLoggedOutUser() {
    // 로그인/회원가입 링크 표시
    const loginLink = document.getElementById('loginLink');
    const registerLink = document.getElementById('registerLink');
    const userMenu = document.getElementById('userMenu');
    
    if (loginLink) loginLink.style.display = 'block';
    if (registerLink) registerLink.style.display = 'block';
    if (userMenu) userMenu.style.display = 'none';
}

// 로그아웃 함수
async function logout() {
    try {
        const response = await fetch('/api/auth/logout', { method: 'POST' });
        if (response.ok) {
            window.location.href = '/';
        }
    } catch (error) {
        console.error('로그아웃 실패:', error);
    }
}

// 홈페이지 초기화
function initHomePage() {
    console.log('홈페이지 초기화');
}

// 요리 검색 페이지 초기화
function initRecipesPage() {
    console.log('요리 검색 페이지 초기화');
}

// 식단 생성 페이지 초기화
function initMealPlanPage() {
    console.log('식단 생성 페이지 초기화');
}

// API 호출 헬퍼 함수
async function apiCall(url, options = {}) {
    try {
        showLoading();
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        let data;
        try {
            data = await response.json();
        } catch (e) {
            // JSON 파싱 실패 시
            throw new Error('서버 응답을 처리할 수 없습니다');
        }
        
        if (!response.ok) {
            // API 에러 응답 처리
            const errorMessage = data.error || data.message || getErrorMessageByStatus(response.status);
            throw new ApiError(errorMessage, response.status, data);
        }
        
        return data;
    } catch (error) {
        if (error instanceof ApiError) {
            showError(error.message, error.status);
        } else if (error.name === 'TypeError' && error.message.includes('fetch')) {
            showError('네트워크 연결을 확인해주세요', 'network');
        } else {
            showError(error.message || '알 수 없는 오류가 발생했습니다', 'unknown');
        }
        throw error;
    } finally {
        hideLoading();
    }
}

// 커스텀 에러 클래스
class ApiError extends Error {
    constructor(message, status, data) {
        super(message);
        this.name = 'ApiError';
        this.status = status;
        this.data = data;
    }
}

// HTTP 상태 코드별 기본 에러 메시지
function getErrorMessageByStatus(status) {
    const messages = {
        400: '잘못된 요청입니다',
        401: '로그인이 필요합니다',
        403: '접근 권한이 없습니다',
        404: '요청한 리소스를 찾을 수 없습니다',
        409: '이미 존재하는 데이터입니다',
        429: '너무 많은 요청이 발생했습니다. 잠시 후 다시 시도해주세요',
        500: '서버 오류가 발생했습니다',
        502: '서버가 일시적으로 이용할 수 없습니다',
        503: '서비스를 일시적으로 사용할 수 없습니다'
    };
    return messages[status] || '요청 처리 중 오류가 발생했습니다';
}

// 로딩 상태 표시
function showLoading(element) {
    if (element) {
        element.innerHTML = '<div class="text-center"><div class="loading"></div></div>';
    }
}

// 에러 메시지 표시 (개선된 버전)
function showError(message, type = 'error') {
    // 에러 타입별 스타일링
    const errorTypes = {
        'error': { class: 'bg-danger', icon: 'fas fa-exclamation-triangle' },
        'warning': { class: 'bg-warning text-dark', icon: 'fas fa-exclamation-circle' },
        'network': { class: 'bg-secondary', icon: 'fas fa-wifi' },
        'unknown': { class: 'bg-dark', icon: 'fas fa-question-circle' },
        401: { class: 'bg-warning text-dark', icon: 'fas fa-lock' },
        403: { class: 'bg-danger', icon: 'fas fa-ban' },
        404: { class: 'bg-info', icon: 'fas fa-search' },
        500: { class: 'bg-danger', icon: 'fas fa-server' }
    };
    
    const errorStyle = errorTypes[type] || errorTypes['error'];
    
    // 토스트 알림으로 에러 표시
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white ${errorStyle.class} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="${errorStyle.icon} me-2"></i>${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    // 토스트 컨테이너가 없으면 생성
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast, { delay: 5000 });
    bsToast.show();
    
    // 토스트가 사라진 후 DOM에서 제거
    toast.addEventListener('hidden.bs.toast', () => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    });
}

// 성공 메시지 표시
function showSuccess(message) {
    const toast = document.createElement('div');
    toast.className = 'toast align-items-center text-white bg-success border-0';
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="fas fa-check-circle me-2"></i>${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast, { delay: 3000 });
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', () => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    });
}

// 요리 카드 생성
function createRecipeCard(recipe) {
    return `
        <div class="col-md-6 col-lg-4 mb-4">
            <div class="card recipe-card h-100 border-0 shadow-sm">
                <div class="card-img-top bg-light d-flex align-items-center justify-content-center" 
                     style="height: 200px;">
                    ${recipe.image_url ? 
                        `<img src="${recipe.image_url}" alt="${recipe.name}" class="img-fluid">` :
                        `<i class="fas fa-utensils fa-3x text-muted"></i>`
                    }
                </div>
                <div class="card-body">
                    <h5 class="card-title">${recipe.name}</h5>
                    <div class="recipe-info mb-3">
                        <small class="text-muted">
                            <i class="fas fa-fire me-1"></i>${recipe.calories}kcal
                            <i class="fas fa-won-sign ms-3 me-1"></i>${recipe.price.toLocaleString()}원
                            <i class="fas fa-clock ms-3 me-1"></i>${recipe.cooking_time}분
                        </small>
                    </div>
                    <div class="d-flex justify-content-between align-items-center">
                        <span class="badge bg-primary">${recipe.category[0]}</span>
                        <div>
                            <button class="btn btn-sm btn-outline-secondary me-2" 
                                    onclick="toggleFavorite(${recipe.id})">
                                <i class="fas fa-heart"></i>
                            </button>
                            <a href="/recipe/${recipe.id}" class="btn btn-sm btn-outline-primary">상세보기</a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// 즐겨찾기 토글
async function toggleFavorite(recipeId) {
    if (!currentUser) {
        alert('로그인이 필요합니다.');
        return;
    }
    
    try {
        const response = await apiCall(`/api/user/favorites/${recipeId}`, {
            method: 'POST'
        });
        
        if (response.success) {
            // UI 업데이트
            const heartIcon = document.querySelector(`button[onclick="toggleFavorite(${recipeId})"] i`);
            if (heartIcon) {
                heartIcon.classList.toggle('fas');
                heartIcon.classList.toggle('far');
            }
        }
    } catch (error) {
        console.error('즐겨찾기 토글 실패:', error);
    }
}

// 검색 및 페이지네이션 유틸리티
function buildSearchParams(filters = {}) {
    const params = new URLSearchParams();
    
    Object.keys(filters).forEach(key => {
        if (filters[key] !== null && filters[key] !== undefined && filters[key] !== '') {
            params.append(key, filters[key]);
        }
    });
    
    return params.toString();
}

function createPagination(currentPage, totalPages, onPageClick) {
    if (totalPages <= 1) return '';
    
    let pagination = '<nav><ul class="pagination justify-content-center">';
    
    // 이전 페이지
    if (currentPage > 1) {
        pagination += `<li class="page-item">
            <button class="page-link" onclick="${onPageClick}(${currentPage - 1})">이전</button>
        </li>`;
    }
    
    // 페이지 번호들
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);
    
    for (let i = startPage; i <= endPage; i++) {
        const active = i === currentPage ? 'active' : '';
        pagination += `<li class="page-item ${active}">
            <button class="page-link" onclick="${onPageClick}(${i})">${i}</button>
        </li>`;
    }
    
    // 다음 페이지
    if (currentPage < totalPages) {
        pagination += `<li class="page-item">
            <button class="page-link" onclick="${onPageClick}(${currentPage + 1})">다음</button>
        </li>`;
    }
    
    pagination += '</ul></nav>';
    return pagination;
}

// 고급 검색 기능
async function performAdvancedSearch(searchParams) {
    try {
        const response = await fetch(`/api/recipes?${buildSearchParams(searchParams)}`);
        if (!response.ok) {
            throw new Error('검색 요청 실패');
        }
        return await response.json();
    } catch (error) {
        console.error('검색 실패:', error);
        throw error;
    }
}

// 검색 필터 옵션 로드
async function loadSearchFilters() {
    try {
        const response = await fetch('/api/search/filters');
        if (!response.ok) {
            throw new Error('필터 옵션 로드 실패');
        }
        return await response.json();
    } catch (error) {
        console.error('필터 옵션 로드 실패:', error);
        return null;
    }
}

// 검색 결과 하이라이트
function highlightSearchTerm(text, searchTerm) {
    if (!searchTerm || !text) return text;
    
    const regex = new RegExp(`(${searchTerm})`, 'gi');
    return text.replace(regex, '<mark>$1</mark>');
}

// 필터 상태 저장/복원
function saveFilterState(filters) {
    localStorage.setItem('recipeFilters', JSON.stringify(filters));
}

function loadFilterState() {
    const saved = localStorage.getItem('recipeFilters');
    return saved ? JSON.parse(saved) : {};
}

// 검색 히스토리 관리
function addToSearchHistory(searchTerm) {
    if (!searchTerm) return;
    
    let history = JSON.parse(localStorage.getItem('searchHistory') || '[]');
    
    // 중복 제거
    history = history.filter(term => term !== searchTerm);
    
    // 맨 앞에 추가
    history.unshift(searchTerm);
    
    // 최대 10개까지만 저장
    history = history.slice(0, 10);
    
    localStorage.setItem('searchHistory', JSON.stringify(history));
}

function getSearchHistory() {
    return JSON.parse(localStorage.getItem('searchHistory') || '[]');
}

// 검색 자동완성
function createSearchSuggestions(searchTerm, suggestions) {
    if (!suggestions || suggestions.length === 0) return '';
    
    return suggestions.map(suggestion => `
        <div class="dropdown-item" onclick="selectSuggestion('${suggestion}')">
            ${highlightSearchTerm(suggestion, searchTerm)}
        </div>
    `).join('');
}

function selectSuggestion(suggestion) {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.value = suggestion;
        // 검색 실행
        const searchForm = document.getElementById('searchForm');
        if (searchForm) {
            searchForm.dispatchEvent(new Event('submit'));
        }
    }
}

// 유틸리티 함수들
function formatNumber(num) {
    return num.toLocaleString('ko-KR');
}

function formatCalories(calories) {
    return `${calories}kcal`;
}

function formatPrice(price) {
    return `${price.toLocaleString('ko-KR')}원`;
}

function formatTime(minutes) {
    if (minutes < 60) {
        return `${minutes}분`;
    } else {
        const hours = Math.floor(minutes / 60);
        const mins = minutes % 60;
        return mins > 0 ? `${hours}시간 ${mins}분` : `${hours}시간`;
    }
}
