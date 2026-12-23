bool isPalindrome(int x) {
    int n = x;
    int r;
    long long rev=0;
    if (n<0){
        return false;
    }
    while(n>0){
        r=n%10;
        rev=rev*10+r;
        n=n/10;
    }
    if(x==rev){
        return true;
    }
    else{
        return false;
    }
}



    
    
