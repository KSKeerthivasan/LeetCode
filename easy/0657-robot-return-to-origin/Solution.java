class Solution {
    public boolean judgeCircle(String moves) {
        int UD=0,LR=0;
        int c=moves.length();
        if(c%2!=0){
            return false;
        }
        for(int i=0;i<c;i++){
            char ch = moves.charAt(i);
            if(ch=='U'){
                UD+=1;
            }else if(ch=='D'){
                UD-=1;
            }else if(ch=='R'){
                LR+=1;
            }else{
                LR-=1;
            }
        }
        if(UD==0 && LR==0){
            return true;
        }
        return false;
    }
}
